"""
Stock management endpoints.
"""
from typing import List, Dict, Any
from app import dynamo, keys
from app.models import StockItem, StockUpdate, StockListResponse, Film, get_current_timestamp
from app.routes.refs import list_films


def list_stock() -> StockListResponse:
    """List all stock items with film details."""
    # Get all stock items
    result = dynamo.query_items(
        pk=keys.user_pk(),
        sk_condition='begins_with(SK, :prefix)',
        expression_values={':prefix': keys.STOCK_PREFIX}
    )
    
    # Get all films for lookup
    films = list_films()
    films_by_id = {film.filmId: film for film in films}
    
    stock_items = []
    for item in result['Items']:
        film_id = item['filmId']
        film = films_by_id.get(film_id)
        
        if film:  # Only include if film still exists
            stock_items.append(StockItem(
                filmId=film_id,
                quantity=item.get('quantity', 0),
                film=film,
                updatedAt=item['updatedAt']
            ))
    
    # Sort by manufacturer and name
    stock_items.sort(key=lambda x: (x.film.manufacturer or '', x.film.name.lower()))
    
    return StockListResponse(items=stock_items)


def update_stock(film_id: str, data: StockUpdate) -> StockItem:
    """Update stock quantity for a film."""
    # Check if film exists
    film_item = dynamo.get_item(keys.user_pk(), keys.film_sk(film_id))
    if not film_item:
        raise ValueError('Film not found')
    
    now = get_current_timestamp()
    
    # Update or create stock item
    stock_item = {
        'PK': keys.user_pk(),
        'SK': keys.stock_sk(film_id),
        'entity': 'STOCK',
        'filmId': film_id,
        'quantity': data.quantity,
        'updatedAt': now
    }
    
    dynamo.put_item(stock_item)
    
    # Build Film object for response
    film = Film(
        filmId=film_id,
        manufacturer=film_item.get('manufacturer'),
        name=film_item['name'],
        iso=film_item.get('iso'),
        format=film_item['format'],
        filmType=film_item['filmType'],
        createdAt=film_item['createdAt'],
        updatedAt=film_item['updatedAt']
    )
    
    return StockItem(
        filmId=film_id,
        quantity=data.quantity,
        film=film,
        updatedAt=now
    )


def reconcile_stock() -> Dict[str, Any]:
    """
    Ensure stock items exist for all films.
    Creates missing stock items with quantity 0.
    """
    films = list_films()
    now = get_current_timestamp()
    
    created_count = 0
    
    for film in films:
        # Check if stock item exists
        stock_exists = dynamo.check_item_exists(
            keys.user_pk(),
            keys.stock_sk(film.filmId)
        )
        
        if not stock_exists:
            # Create stock item with quantity 0
            stock_item = {
                'PK': keys.user_pk(),
                'SK': keys.stock_sk(film.filmId),
                'entity': 'STOCK',
                'filmId': film.filmId,
                'quantity': 0,
                'updatedAt': now
            }
            dynamo.put_item(stock_item)
            created_count += 1
    
    return {
        'message': 'Stock reconciliation complete',
        'created': created_count,
        'total_films': len(films)
    }
