"""
Reference data CRUD endpoints (cameras, lenses, films, developers).
"""
from typing import Dict, Any, List
from ulid import ULID
from app import dynamo, keys, models
from app.models import (
    Camera, CameraCreate, CameraUpdate,
    Lens, LensCreate, LensUpdate,
    Film, FilmCreate, FilmUpdate,
    Developer, DeveloperCreate, DeveloperUpdate,
    AllReferencesResponse,
    get_current_timestamp
)


def list_cameras() -> List[Camera]:
    """List all cameras."""
    result = dynamo.query_items(
        pk=keys.user_pk(),
        sk_condition='begins_with(SK, :prefix)',
        expression_values={':prefix': keys.CAMERA_PREFIX}
    )
    
    cameras = []
    for item in result['Items']:
        cameras.append(Camera(
            cameraId=keys.extract_id_from_sk(item['SK']),
            name=item['name'],
            createdAt=item['createdAt'],
            updatedAt=item['updatedAt']
        ))
    
    return sorted(cameras, key=lambda x: x.name.lower())


def create_camera(data: CameraCreate) -> Camera:
    """Create a new camera."""
    camera_id = str(ULID())
    now = get_current_timestamp()
    
    item = {
        'PK': keys.user_pk(),
        'SK': keys.camera_sk(camera_id),
        'entity': 'CAMERA',
        'cameraId': camera_id,
        'name': data.name,
        'createdAt': now,
        'updatedAt': now
    }
    
    # Ensure no duplicate
    success = dynamo.put_item(item, condition_expression='attribute_not_exists(PK)')
    if not success:
        raise ValueError('Camera already exists')
    
    return Camera(
        cameraId=camera_id,
        name=data.name,
        createdAt=now,
        updatedAt=now
    )


def update_camera(camera_id: str, data: CameraUpdate) -> Camera:
    """Update a camera."""
    now = get_current_timestamp()
    
    # Check if exists
    existing = dynamo.get_item(keys.user_pk(), keys.camera_sk(camera_id))
    if not existing:
        raise ValueError('Camera not found')
    
    item = {
        'PK': keys.user_pk(),
        'SK': keys.camera_sk(camera_id),
        'entity': 'CAMERA',
        'cameraId': camera_id,
        'name': data.name,
        'createdAt': existing['createdAt'],
        'updatedAt': now
    }
    
    dynamo.put_item(item)
    
    return Camera(
        cameraId=camera_id,
        name=data.name,
        createdAt=existing['createdAt'],
        updatedAt=now
    )


def delete_camera(camera_id: str) -> None:
    """Delete a camera (blocked if referenced by shoots)."""
    # Check if camera is referenced by any shoots
    count = dynamo.count_items_in_gsi(
        index_name='GSI1',
        pk_name='GSI1PK',
        pk_value=keys.shoot_gsi1_pk(camera_id)
    )
    
    if count > 0:
        raise ValueError(f'Cannot delete camera: {count} shoot(s) reference this camera')
    
    # Delete the camera
    success = dynamo.delete_item(
        keys.user_pk(),
        keys.camera_sk(camera_id),
        condition_expression='attribute_exists(PK)'
    )
    
    if not success:
        raise ValueError('Camera not found')


# Lenses
def list_lenses() -> List[Lens]:
    """List all lenses."""
    result = dynamo.query_items(
        pk=keys.user_pk(),
        sk_condition='begins_with(SK, :prefix)',
        expression_values={':prefix': keys.LENS_PREFIX}
    )
    
    lenses = []
    for item in result['Items']:
        lenses.append(Lens(
            lensId=keys.extract_id_from_sk(item['SK']),
            name=item['name'],
            createdAt=item['createdAt'],
            updatedAt=item['updatedAt']
        ))
    
    return sorted(lenses, key=lambda x: x.name.lower())


def create_lens(data: LensCreate) -> Lens:
    """Create a new lens."""
    lens_id = str(ULID())
    now = get_current_timestamp()
    
    item = {
        'PK': keys.user_pk(),
        'SK': keys.lens_sk(lens_id),
        'entity': 'LENS',
        'lensId': lens_id,
        'name': data.name,
        'createdAt': now,
        'updatedAt': now
    }
    
    success = dynamo.put_item(item, condition_expression='attribute_not_exists(PK)')
    if not success:
        raise ValueError('Lens already exists')
    
    return Lens(
        lensId=lens_id,
        name=data.name,
        createdAt=now,
        updatedAt=now
    )


def update_lens(lens_id: str, data: LensUpdate) -> Lens:
    """Update a lens."""
    now = get_current_timestamp()
    
    existing = dynamo.get_item(keys.user_pk(), keys.lens_sk(lens_id))
    if not existing:
        raise ValueError('Lens not found')
    
    item = {
        'PK': keys.user_pk(),
        'SK': keys.lens_sk(lens_id),
        'entity': 'LENS',
        'lensId': lens_id,
        'name': data.name,
        'createdAt': existing['createdAt'],
        'updatedAt': now
    }
    
    dynamo.put_item(item)
    
    return Lens(
        lensId=lens_id,
        name=data.name,
        createdAt=existing['createdAt'],
        updatedAt=now
    )


def delete_lens(lens_id: str) -> None:
    """Delete a lens (no reference check needed - lens is optional)."""
    success = dynamo.delete_item(
        keys.user_pk(),
        keys.lens_sk(lens_id),
        condition_expression='attribute_exists(PK)'
    )
    
    if not success:
        raise ValueError('Lens not found')


# Films
def list_films() -> List[Film]:
    """List all films."""
    result = dynamo.query_items(
        pk=keys.user_pk(),
        sk_condition='begins_with(SK, :prefix)',
        expression_values={':prefix': keys.FILM_PREFIX}
    )
    
    films = []
    for item in result['Items']:
        films.append(Film(
            filmId=keys.extract_id_from_sk(item['SK']),
            manufacturer=item.get('manufacturer'),
            name=item['name'],
            iso=item.get('iso'),
            format=item['format'],
            filmType=item['filmType'],
            createdAt=item['createdAt'],
            updatedAt=item['updatedAt']
        ))
    
    return sorted(films, key=lambda x: (x.manufacturer or '', x.name.lower()))


def create_film(data: FilmCreate) -> Film:
    """Create a new film and auto-create stock item."""
    film_id = str(ULID())
    now = get_current_timestamp()
    
    film_item = {
        'PK': keys.user_pk(),
        'SK': keys.film_sk(film_id),
        'entity': 'FILM',
        'filmId': film_id,
        'name': data.name,
        'format': data.format,
        'filmType': data.filmType,
        'createdAt': now,
        'updatedAt': now
    }
    
    if data.manufacturer:
        film_item['manufacturer'] = data.manufacturer
    if data.iso:
        film_item['iso'] = data.iso
    
    success = dynamo.put_item(film_item, condition_expression='attribute_not_exists(PK)')
    if not success:
        raise ValueError('Film already exists')
    
    # Auto-create stock item with quantity 0
    stock_item = {
        'PK': keys.user_pk(),
        'SK': keys.stock_sk(film_id),
        'entity': 'STOCK',
        'filmId': film_id,
        'quantity': 0,
        'updatedAt': now
    }
    dynamo.put_item(stock_item)
    
    return Film(
        filmId=film_id,
        manufacturer=data.manufacturer,
        name=data.name,
        iso=data.iso,
        format=data.format,
        filmType=data.filmType,
        createdAt=now,
        updatedAt=now
    )


def update_film(film_id: str, data: FilmUpdate) -> Film:
    """Update a film."""
    now = get_current_timestamp()
    
    existing = dynamo.get_item(keys.user_pk(), keys.film_sk(film_id))
    if not existing:
        raise ValueError('Film not found')
    
    item = {
        'PK': keys.user_pk(),
        'SK': keys.film_sk(film_id),
        'entity': 'FILM',
        'filmId': film_id,
        'name': data.name,
        'format': data.format,
        'filmType': data.filmType,
        'createdAt': existing['createdAt'],
        'updatedAt': now
    }
    
    if data.manufacturer:
        item['manufacturer'] = data.manufacturer
    if data.iso:
        item['iso'] = data.iso
    
    dynamo.put_item(item)
    
    return Film(
        filmId=film_id,
        manufacturer=data.manufacturer,
        name=data.name,
        iso=data.iso,
        format=data.format,
        filmType=data.filmType,
        createdAt=existing['createdAt'],
        updatedAt=now
    )


def delete_film(film_id: str) -> None:
    """Delete a film (blocked if referenced by shoots)."""
    # Check if film is referenced by any shoots
    count = dynamo.count_items_in_gsi(
        index_name='GSI2',
        pk_name='GSI2PK',
        pk_value=keys.shoot_gsi2_pk(film_id)
    )
    
    if count > 0:
        raise ValueError(f'Cannot delete film: {count} shoot(s) reference this film')
    
    # Delete the film
    success = dynamo.delete_item(
        keys.user_pk(),
        keys.film_sk(film_id),
        condition_expression='attribute_exists(PK)'
    )
    
    if not success:
        raise ValueError('Film not found')
    
    # Also delete stock item
    dynamo.delete_item(keys.user_pk(), keys.stock_sk(film_id))


# Developers
def list_developers() -> List[Developer]:
    """List all developers."""
    result = dynamo.query_items(
        pk=keys.user_pk(),
        sk_condition='begins_with(SK, :prefix)',
        expression_values={':prefix': keys.DEVELOPER_PREFIX}
    )
    
    developers = []
    for item in result['Items']:
        developers.append(Developer(
            developerId=keys.extract_id_from_sk(item['SK']),
            name=item['name'],
            dilution=item.get('dilution'),
            devType=item.get('devType'),
            createdAt=item['createdAt'],
            updatedAt=item['updatedAt']
        ))
    
    return sorted(developers, key=lambda x: x.name.lower())


def create_developer(data: DeveloperCreate) -> Developer:
    """Create a new developer."""
    developer_id = str(ULID())
    now = get_current_timestamp()
    
    item = {
        'PK': keys.user_pk(),
        'SK': keys.developer_sk(developer_id),
        'entity': 'DEV',
        'developerId': developer_id,
        'name': data.name,
        'createdAt': now,
        'updatedAt': now
    }
    
    if data.dilution:
        item['dilution'] = data.dilution
    if data.devType:
        item['devType'] = data.devType
    
    success = dynamo.put_item(item, condition_expression='attribute_not_exists(PK)')
    if not success:
        raise ValueError('Developer already exists')
    
    return Developer(
        developerId=developer_id,
        name=data.name,
        dilution=data.dilution,
        devType=data.devType,
        createdAt=now,
        updatedAt=now
    )


def update_developer(developer_id: str, data: DeveloperUpdate) -> Developer:
    """Update a developer."""
    now = get_current_timestamp()
    
    existing = dynamo.get_item(keys.user_pk(), keys.developer_sk(developer_id))
    if not existing:
        raise ValueError('Developer not found')
    
    item = {
        'PK': keys.user_pk(),
        'SK': keys.developer_sk(developer_id),
        'entity': 'DEV',
        'developerId': developer_id,
        'name': data.name,
        'createdAt': existing['createdAt'],
        'updatedAt': now
    }
    
    if data.dilution:
        item['dilution'] = data.dilution
    if data.devType:
        item['devType'] = data.devType
    
    dynamo.put_item(item)
    
    return Developer(
        developerId=developer_id,
        name=data.name,
        dilution=data.dilution,
        devType=data.devType,
        createdAt=existing['createdAt'],
        updatedAt=now
    )


def delete_developer(developer_id: str) -> None:
    """Delete a developer (no reference check needed - developer is optional)."""
    success = dynamo.delete_item(
        keys.user_pk(),
        keys.developer_sk(developer_id),
        condition_expression='attribute_exists(PK)'
    )
    
    if not success:
        raise ValueError('Developer not found')


# Convenience endpoint
def get_all_references() -> AllReferencesResponse:
    """Get all reference data in one call."""
    return AllReferencesResponse(
        cameras=list_cameras(),
        lenses=list_lenses(),
        films=list_films(),
        developers=list_developers()
    )
