"""
Shoots CRUD and query endpoints.
"""
from typing import List, Optional, Dict, Any
from ulid import ULID
from app import dynamo, keys
from app.models import (
    Shoot, ShootCreate, ShootUpdate, ShootListResponse,
    encode_cursor, decode_cursor, get_current_timestamp
)


def _item_to_shoot(item: Dict[str, Any]) -> Shoot:
    """Convert DynamoDB item to Shoot model."""
    return Shoot(
        shootId=item['shootId'],
        shootDate=item['shootDate'],
        cameraId=item['cameraId'],
        lensId=item.get('lensId'),
        filmId=item['filmId'],
        developerId=item.get('developerId'),
        format=item['format'],
        filmType=item['filmType'],
        iso=item.get('iso'),
        pushedRaw=item.get('pushedRaw'),
        pushedStops=item.get('pushedStops'),
        subject=item.get('subject'),
        notes=item.get('notes'),
        createdAt=item['createdAt'],
        updatedAt=item['updatedAt']
    )


def validate_references(camera_id: str, film_id: str, 
                       lens_id: Optional[str] = None,
                       developer_id: Optional[str] = None) -> None:
    """Validate that referenced IDs exist."""
    # Check camera exists
    if not dynamo.check_item_exists(keys.user_pk(), keys.camera_sk(camera_id)):
        raise ValueError(f'Camera not found: {camera_id}')
    
    # Check film exists
    if not dynamo.check_item_exists(keys.user_pk(), keys.film_sk(film_id)):
        raise ValueError(f'Film not found: {film_id}')
    
    # Check lens if provided
    if lens_id and not dynamo.check_item_exists(keys.user_pk(), keys.lens_sk(lens_id)):
        raise ValueError(f'Lens not found: {lens_id}')
    
    # Check developer if provided
    if developer_id and not dynamo.check_item_exists(keys.user_pk(), keys.developer_sk(developer_id)):
        raise ValueError(f'Developer not found: {developer_id}')


def list_shoots(from_date: Optional[str] = None,
                to_date: Optional[str] = None,
                limit: int = 100,
                cursor: Optional[str] = None) -> ShootListResponse:
    """
    List shoots with optional date range filtering and pagination.
    Default: recent first (descending order).
    """
    exclusive_start_key = decode_cursor(cursor)
    
    # Build SK condition for date range
    sk_condition = 'begins_with(SK, :prefix)'
    expression_values = {':prefix': keys.SHOOT_PREFIX}
    
    if from_date and to_date:
        # Query between dates
        sk_condition = 'SK BETWEEN :from_sk AND :to_sk'
        expression_values = {
            ':from_sk': keys.shoot_sk(from_date, ''),
            ':to_sk': keys.shoot_sk(to_date, '~')  # ~ sorts after all ULIDs
        }
    elif from_date:
        # Query from date onwards
        sk_condition = 'SK >= :from_sk'
        expression_values = {':from_sk': keys.shoot_sk(from_date, '')}
    elif to_date:
        # Query up to date
        sk_condition = 'SK <= :to_sk'
        expression_values = {':to_sk': keys.shoot_sk(to_date, '~')}
    
    result = dynamo.query_items(
        pk=keys.user_pk(),
        sk_condition=sk_condition,
        expression_values=expression_values,
        limit=limit,
        exclusive_start_key=exclusive_start_key,
        scan_index_forward=False  # Recent first
    )
    
    shoots = [_item_to_shoot(item) for item in result['Items']]
    next_cursor = encode_cursor(result.get('LastEvaluatedKey'))
    
    return ShootListResponse(items=shoots, cursor=next_cursor)


def get_shoot(shoot_id: str) -> Shoot:
    """Get a single shoot by ID."""
    # We need to query by shoot_id since we don't know the date
    # Query all shoots and filter by shootId
    result = dynamo.query_items(
        pk=keys.user_pk(),
        sk_condition='begins_with(SK, :prefix)',
        expression_values={':prefix': keys.SHOOT_PREFIX}
    )
    
    for item in result['Items']:
        if item.get('shootId') == shoot_id:
            return _item_to_shoot(item)
    
    raise ValueError('Shoot not found')


def create_shoot(data: ShootCreate) -> Shoot:
    """Create a new shoot."""
    # Validate references
    validate_references(
        camera_id=data.cameraId,
        film_id=data.filmId,
        lens_id=data.lensId,
        developer_id=data.developerId
    )
    
    shoot_id = str(ULID())
    now = get_current_timestamp()
    
    item = {
        'PK': keys.user_pk(),
        'SK': keys.shoot_sk(data.shootDate, shoot_id),
        'entity': 'SHOOT',
        'shootId': shoot_id,
        'shootDate': data.shootDate,
        'cameraId': data.cameraId,
        'filmId': data.filmId,
        'format': data.format,
        'filmType': data.filmType,
        'createdAt': now,
        'updatedAt': now,
        # GSI keys
        'GSI1PK': keys.shoot_gsi1_pk(data.cameraId),
        'GSI1SK': keys.shoot_gsi1_sk(data.shootDate, shoot_id),
        'GSI2PK': keys.shoot_gsi2_pk(data.filmId),
        'GSI2SK': keys.shoot_gsi2_sk(data.shootDate, shoot_id)
    }
    
    # Optional fields
    if data.lensId:
        item['lensId'] = data.lensId
    if data.developerId:
        item['developerId'] = data.developerId
    if data.iso is not None:
        item['iso'] = data.iso
    if data.pushedRaw:
        item['pushedRaw'] = data.pushedRaw
    if data.pushedStops is not None:
        item['pushedStops'] = data.pushedStops
    if data.subject:
        item['subject'] = data.subject
    if data.notes:
        item['notes'] = data.notes
    
    dynamo.put_item(item)
    
    return _item_to_shoot(item)


def update_shoot(shoot_id: str, data: ShootUpdate) -> Shoot:
    """Update a shoot."""
    # Validate references
    validate_references(
        camera_id=data.cameraId,
        film_id=data.filmId,
        lens_id=data.lensId,
        developer_id=data.developerId
    )
    
    # Get existing shoot to preserve createdAt and get current SK
    existing_shoot = get_shoot(shoot_id)
    now = get_current_timestamp()
    
    # Delete old item (SK might change if date changed)
    old_sk = keys.shoot_sk(existing_shoot.shootDate, shoot_id)
    dynamo.delete_item(keys.user_pk(), old_sk)
    
    # Create new item with updated data
    item = {
        'PK': keys.user_pk(),
        'SK': keys.shoot_sk(data.shootDate, shoot_id),
        'entity': 'SHOOT',
        'shootId': shoot_id,
        'shootDate': data.shootDate,
        'cameraId': data.cameraId,
        'filmId': data.filmId,
        'format': data.format,
        'filmType': data.filmType,
        'createdAt': existing_shoot.createdAt,
        'updatedAt': now,
        # GSI keys
        'GSI1PK': keys.shoot_gsi1_pk(data.cameraId),
        'GSI1SK': keys.shoot_gsi1_sk(data.shootDate, shoot_id),
        'GSI2PK': keys.shoot_gsi2_pk(data.filmId),
        'GSI2SK': keys.shoot_gsi2_sk(data.shootDate, shoot_id)
    }
    
    # Optional fields
    if data.lensId:
        item['lensId'] = data.lensId
    if data.developerId:
        item['developerId'] = data.developerId
    if data.iso is not None:
        item['iso'] = data.iso
    if data.pushedRaw:
        item['pushedRaw'] = data.pushedRaw
    if data.pushedStops is not None:
        item['pushedStops'] = data.pushedStops
    if data.subject:
        item['subject'] = data.subject
    if data.notes:
        item['notes'] = data.notes
    
    dynamo.put_item(item)
    
    return _item_to_shoot(item)


def delete_shoot(shoot_id: str) -> None:
    """Delete a shoot."""
    # Get shoot to find its SK
    shoot = get_shoot(shoot_id)
    sk = keys.shoot_sk(shoot.shootDate, shoot_id)
    
    success = dynamo.delete_item(
        keys.user_pk(),
        sk,
        condition_expression='attribute_exists(PK)'
    )
    
    if not success:
        raise ValueError('Shoot not found')


def list_shoots_by_camera(camera_id: str,
                          from_date: Optional[str] = None,
                          to_date: Optional[str] = None,
                          limit: int = 100,
                          cursor: Optional[str] = None) -> ShootListResponse:
    """List shoots filtered by camera."""
    exclusive_start_key = decode_cursor(cursor)
    
    # Build SK condition for date range
    sk_condition = None
    expression_values = None
    
    if from_date and to_date:
        sk_condition = 'GSI1SK BETWEEN :from_sk AND :to_sk'
        expression_values = {
            ':from_sk': keys.shoot_gsi1_sk(from_date, ''),
            ':to_sk': keys.shoot_gsi1_sk(to_date, '~')
        }
    elif from_date:
        sk_condition = 'GSI1SK >= :from_sk'
        expression_values = {':from_sk': keys.shoot_gsi1_sk(from_date, '')}
    elif to_date:
        sk_condition = 'GSI1SK <= :to_sk'
        expression_values = {':to_sk': keys.shoot_gsi1_sk(to_date, '~')}
    
    result = dynamo.query_gsi(
        index_name='GSI1',
        pk_name='GSI1PK',
        pk_value=keys.shoot_gsi1_pk(camera_id),
        sk_condition=sk_condition,
        expression_values=expression_values,
        limit=limit,
        exclusive_start_key=exclusive_start_key,
        scan_index_forward=False
    )
    
    shoots = [_item_to_shoot(item) for item in result['Items']]
    next_cursor = encode_cursor(result.get('LastEvaluatedKey'))
    
    return ShootListResponse(items=shoots, cursor=next_cursor)


def list_shoots_by_film(film_id: str,
                        from_date: Optional[str] = None,
                        to_date: Optional[str] = None,
                        limit: int = 100,
                        cursor: Optional[str] = None) -> ShootListResponse:
    """List shoots filtered by film."""
    exclusive_start_key = decode_cursor(cursor)
    
    # Build SK condition for date range
    sk_condition = None
    expression_values = None
    
    if from_date and to_date:
        sk_condition = 'GSI2SK BETWEEN :from_sk AND :to_sk'
        expression_values = {
            ':from_sk': keys.shoot_gsi2_sk(from_date, ''),
            ':to_sk': keys.shoot_gsi2_sk(to_date, '~')
        }
    elif from_date:
        sk_condition = 'GSI2SK >= :from_sk'
        expression_values = {':from_sk': keys.shoot_gsi2_sk(from_date, '')}
    elif to_date:
        sk_condition = 'GSI2SK <= :to_sk'
        expression_values = {':to_sk': keys.shoot_gsi2_sk(to_date, '~')}
    
    result = dynamo.query_gsi(
        index_name='GSI2',
        pk_name='GSI2PK',
        pk_value=keys.shoot_gsi2_pk(film_id),
        sk_condition=sk_condition,
        expression_values=expression_values,
        limit=limit,
        exclusive_start_key=exclusive_start_key,
        scan_index_forward=False
    )
    
    shoots = [_item_to_shoot(item) for item in result['Items']]
    next_cursor = encode_cursor(result.get('LastEvaluatedKey'))
    
    return ShootListResponse(items=shoots, cursor=next_cursor)
