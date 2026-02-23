"""
Lambda handler with routing for all API endpoints.
"""
import json
from typing import Dict, Any, Optional
from pydantic import ValidationError
from app.routes import refs, shoots, stock, dash
from app.models import (
    CameraCreate, CameraUpdate,
    LensCreate, LensUpdate,
    FilmCreate, FilmUpdate,
    DeveloperCreate, DeveloperUpdate,
    ShootCreate, ShootUpdate,
    StockUpdate,
    ErrorResponse
)


def json_response(status_code: int, body: Any) -> Dict[str, Any]:
    """Build API Gateway response."""
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'authorization,content-type',
            'Access-Control-Allow-Methods': 'GET,POST,PUT,DELETE,OPTIONS'
        },
        'body': json.dumps(body, default=str)
    }


def error_response(status_code: int, error: str, message: str, details: Optional[Dict] = None) -> Dict[str, Any]:
    """Build error response."""
    error_obj = ErrorResponse(error=error, message=message, details=details)
    return json_response(status_code, error_obj.model_dump())


def get_path_param(event: Dict[str, Any], param: str) -> Optional[str]:
    """Extract path parameter from event."""
    return event.get('pathParameters', {}).get(param)


def get_query_param(event: Dict[str, Any], param: str, default: Optional[str] = None) -> Optional[str]:
    """Extract query parameter from event."""
    return event.get('queryStringParameters', {}).get(param, default) if event.get('queryStringParameters') else default


def parse_body(event: Dict[str, Any], model_class):
    """Parse and validate request body."""
    body_str = event.get('body', '{}')
    try:
        body_dict = json.loads(body_str) if body_str else {}
        return model_class(**body_dict)
    except json.JSONDecodeError as e:
        raise ValueError(f'Invalid JSON: {str(e)}')
    except ValidationError as e:
        raise ValueError(f'Validation error: {str(e)}')


def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """Main Lambda handler with routing."""
    try:
        method = event.get('requestContext', {}).get('http', {}).get('method', '')
        path = event.get('requestContext', {}).get('http', {}).get('path', '')
        
        # Strip stage prefix and /api (e.g. /dev/api/refs/all -> /refs/all)
        api_index = path.find('/api')
        if api_index >= 0:
            path = path[api_index + 4:]
        
        print(f"Request: {method} {path}")
        
        # OPTIONS for CORS preflight
        if method == 'OPTIONS':
            return json_response(200, {})
        
        # Reference endpoints
        if path == '/refs/all' and method == 'GET':
            result = refs.get_all_references()
            return json_response(200, result.model_dump())
        
        # Cameras
        elif path == '/refs/cameras' and method == 'GET':
            result = refs.list_cameras()
            return json_response(200, [cam.model_dump() for cam in result])
        
        elif path == '/refs/cameras' and method == 'POST':
            data = parse_body(event, CameraCreate)
            result = refs.create_camera(data)
            return json_response(201, result.model_dump())
        
        elif path.startswith('/refs/cameras/') and method == 'PUT':
            camera_id = get_path_param(event, 'cameraId')
            data = parse_body(event, CameraUpdate)
            result = refs.update_camera(camera_id, data)
            return json_response(200, result.model_dump())
        
        elif path.startswith('/refs/cameras/') and method == 'DELETE':
            camera_id = get_path_param(event, 'cameraId')
            refs.delete_camera(camera_id)
            return json_response(204, {})
        
        # Lenses
        elif path == '/refs/lenses' and method == 'GET':
            result = refs.list_lenses()
            return json_response(200, [lens.model_dump() for lens in result])
        
        elif path == '/refs/lenses' and method == 'POST':
            data = parse_body(event, LensCreate)
            result = refs.create_lens(data)
            return json_response(201, result.model_dump())
        
        elif path.startswith('/refs/lenses/') and method == 'PUT':
            lens_id = get_path_param(event, 'lensId')
            data = parse_body(event, LensUpdate)
            result = refs.update_lens(lens_id, data)
            return json_response(200, result.model_dump())
        
        elif path.startswith('/refs/lenses/') and method == 'DELETE':
            lens_id = get_path_param(event, 'lensId')
            refs.delete_lens(lens_id)
            return json_response(204, {})
        
        # Films
        elif path == '/refs/films' and method == 'GET':
            result = refs.list_films()
            return json_response(200, [film.model_dump() for film in result])
        
        elif path == '/refs/films' and method == 'POST':
            data = parse_body(event, FilmCreate)
            result = refs.create_film(data)
            return json_response(201, result.model_dump())
        
        elif path.startswith('/refs/films/') and method == 'PUT':
            film_id = get_path_param(event, 'filmId')
            data = parse_body(event, FilmUpdate)
            result = refs.update_film(film_id, data)
            return json_response(200, result.model_dump())
        
        elif path.startswith('/refs/films/') and method == 'DELETE':
            film_id = get_path_param(event, 'filmId')
            refs.delete_film(film_id)
            return json_response(204, {})
        
        # Developers
        elif path == '/refs/developers' and method == 'GET':
            result = refs.list_developers()
            return json_response(200, [dev.model_dump() for dev in result])
        
        elif path == '/refs/developers' and method == 'POST':
            data = parse_body(event, DeveloperCreate)
            result = refs.create_developer(data)
            return json_response(201, result.model_dump())
        
        elif path.startswith('/refs/developers/') and method == 'PUT':
            developer_id = get_path_param(event, 'developerId')
            data = parse_body(event, DeveloperUpdate)
            result = refs.update_developer(developer_id, data)
            return json_response(200, result.model_dump())
        
        elif path.startswith('/refs/developers/') and method == 'DELETE':
            developer_id = get_path_param(event, 'developerId')
            refs.delete_developer(developer_id)
            return json_response(204, {})
        
        # Shoots
        elif path == '/shoots' and method == 'GET':
            from_date = get_query_param(event, 'from')
            to_date = get_query_param(event, 'to')
            limit = int(get_query_param(event, 'limit', '100'))
            cursor = get_query_param(event, 'cursor')
            result = shoots.list_shoots(from_date, to_date, limit, cursor)
            return json_response(200, result.model_dump())
        
        elif path == '/shoots' and method == 'POST':
            data = parse_body(event, ShootCreate)
            result = shoots.create_shoot(data)
            return json_response(201, result.model_dump())
        
        elif path.startswith('/shoots/by-camera/') and method == 'GET':
            camera_id = get_path_param(event, 'cameraId')
            from_date = get_query_param(event, 'from')
            to_date = get_query_param(event, 'to')
            limit = int(get_query_param(event, 'limit', '100'))
            cursor = get_query_param(event, 'cursor')
            result = shoots.list_shoots_by_camera(camera_id, from_date, to_date, limit, cursor)
            return json_response(200, result.model_dump())
        
        elif path.startswith('/shoots/by-film/') and method == 'GET':
            film_id = get_path_param(event, 'filmId')
            from_date = get_query_param(event, 'from')
            to_date = get_query_param(event, 'to')
            limit = int(get_query_param(event, 'limit', '100'))
            cursor = get_query_param(event, 'cursor')
            result = shoots.list_shoots_by_film(film_id, from_date, to_date, limit, cursor)
            return json_response(200, result.model_dump())
        
        elif path.startswith('/shoots/') and method == 'GET':
            shoot_id = get_path_param(event, 'shootId')
            result = shoots.get_shoot(shoot_id)
            return json_response(200, result.model_dump())
        
        elif path.startswith('/shoots/') and method == 'PUT':
            shoot_id = get_path_param(event, 'shootId')
            data = parse_body(event, ShootUpdate)
            result = shoots.update_shoot(shoot_id, data)
            return json_response(200, result.model_dump())
        
        elif path.startswith('/shoots/') and method == 'DELETE':
            shoot_id = get_path_param(event, 'shootId')
            shoots.delete_shoot(shoot_id)
            return json_response(204, {})
        
        # Stock
        elif path == '/stock' and method == 'GET':
            result = stock.list_stock()
            return json_response(200, result.model_dump())
        
        elif path.startswith('/stock/') and path.endswith('/reconcile') == False and method == 'PUT':
            film_id = get_path_param(event, 'filmId')
            data = parse_body(event, StockUpdate)
            result = stock.update_stock(film_id, data)
            return json_response(200, result.model_dump())
        
        elif path == '/stock/reconcile' and method == 'POST':
            result = stock.reconcile_stock()
            return json_response(200, result)
        
        # Dashboard
        elif path == '/dash/summary' and method == 'GET':
            year = get_query_param(event, 'year', '2026')
            result = dash.get_dashboard_summary(year)
            return json_response(200, result.model_dump())
        
        else:
            return error_response(404, 'NotFound', f'Route not found: {method} {path}')
    
    except ValueError as e:
        return error_response(400, 'BadRequest', str(e))
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return error_response(500, 'InternalServerError', 'An unexpected error occurred', {'error': str(e)})
