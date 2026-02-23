"""
Dashboard aggregation endpoint.
"""
from typing import Dict, List, Any
from collections import defaultdict, Counter
from app import dynamo, keys
from app.models import DashboardSummary, DashboardTotals, MonthlyCount, TopCamera, TopFilm
from app.routes.refs import list_cameras, list_films


def get_dashboard_summary(year: str) -> DashboardSummary:
    """
    Get dashboard summary for a given year.
    Aggregates shoots by format, film type, camera, and film.
    """
    # Query shoots for the year
    from_date = f"{year}-01-01"
    to_date = f"{year}-12-31"
    
    result = dynamo.query_items(
        pk=keys.user_pk(),
        sk_condition='SK BETWEEN :from_sk AND :to_sk',
        expression_values={
            ':from_sk': keys.shoot_sk(from_date, ''),
            ':to_sk': keys.shoot_sk(to_date, '~')
        }
    )
    
    shoots = result['Items']
    
    # Initialize counters
    total_shoots = len(shoots)
    format_counts: Dict[str, int] = defaultdict(int)
    film_type_counts: Dict[str, int] = defaultdict(int)
    monthly_counts: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
    camera_counts: Counter = Counter()
    film_counts: Counter = Counter()
    
    # Aggregate data
    for shoot in shoots:
        shoot_format = shoot.get('format', '')
        film_type = shoot.get('filmType', '')
        shoot_date = shoot.get('shootDate', '')
        camera_id = shoot.get('cameraId', '')
        film_id = shoot.get('filmId', '')
        
        # Format and film type totals
        if shoot_format:
            format_counts[shoot_format] += 1
        if film_type:
            film_type_counts[film_type] += 1
        
        # Monthly counts by format
        if shoot_date and len(shoot_date) >= 7:
            month = shoot_date[:7]  # YYYY-MM
            monthly_counts[month]['total'] += 1
            if shoot_format:
                monthly_counts[month][shoot_format] += 1
        
        # Camera and film counts
        if camera_id:
            camera_counts[camera_id] += 1
        if film_id:
            film_counts[film_id] += 1
    
    # Build totals
    totals = DashboardTotals(
        shoots=total_shoots,
        byFormat=dict(format_counts),
        byFilmType=dict(film_type_counts)
    )
    
    # Build monthly counts (sorted by month)
    monthly_list = []
    for month in sorted(monthly_counts.keys()):
        counts = monthly_counts[month]
        monthly_list.append(MonthlyCount(
            month=month,
            byFormat={k: v for k, v in counts.items() if k != 'total'},
            total=counts['total']
        ))
    
    # Build top cameras (top 5)
    cameras_by_id = {cam.cameraId: cam for cam in list_cameras()}
    top_cameras = []
    for camera_id, count in camera_counts.most_common(5):
        camera = cameras_by_id.get(camera_id)
        if camera:
            top_cameras.append(TopCamera(
                cameraId=camera_id,
                name=camera.name,
                count=count
            ))
    
    # Build top films (top 5)
    films_by_id = {film.filmId: film for film in list_films()}
    top_films = []
    for film_id, count in film_counts.most_common(5):
        film = films_by_id.get(film_id)
        if film:
            # Build label: manufacturer + name or just name
            label = film.name
            if film.manufacturer:
                label = f"{film.manufacturer} {film.name}"
            
            top_films.append(TopFilm(
                filmId=film_id,
                label=label,
                count=count
            ))
    
    return DashboardSummary(
        year=year,
        totals=totals,
        monthlyCounts=monthly_list,
        topCameras=top_cameras,
        topFilms=top_films
    )
