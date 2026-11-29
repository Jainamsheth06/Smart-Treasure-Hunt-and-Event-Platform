from django.urls import path
from . import views

app_name = 'hunt'

urlpatterns = [
    path('<int:hunt_id>/', views.hunt_dashboard, name='dashboard'),
    path('<int:hunt_id>/verify/', views.verify_checkpoint_api, name='verify_checkpoint'),
    path('<int:hunt_id>/hint/', views.reveal_hint_api, name='reveal_hint'),
    path('<int:hunt_id>/leaderboard/', views.leaderboard_view, name='leaderboard'),
    path('<int:hunt_id>/leaderboard/api/', views.leaderboard_api, name='leaderboard_api'),
    path('<int:hunt_id>/qr-sheet/', views.qr_sheet_view, name='qr_sheet'),
]
