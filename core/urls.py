from django.urls import path
from core import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('load-demo/', views.load_demo_data_view, name='load_demo_data'),
    path('samples/', views.samples_list_view, name='samples_list'),
    path('samples/upload/', views.upload_view, name='upload'),
    path('samples/<int:sample_id>/', views.sample_detail_view, name='sample_detail'),
    path('samples/<int:sample_id>/pdf/', views.download_pdf_view, name='download_pdf'),
    path('samples/<int:sample_id>/csv/', views.download_csv_view, name='download_csv'),
    path('taxonomy/', views.taxonomy_view, name='taxonomy'),
    path('unknowns/', views.unknowns_view, name='unknowns'),
    path('biodiversity/', views.biodiversity_view, name='biodiversity'),
    path('threats/', views.threats_view, name='threats'),
    path('map/', views.map_view, name='map'),
    path('reports/', views.reports_view, name='reports'),
    path('methodology/', views.methodology_view, name='methodology'),
]
