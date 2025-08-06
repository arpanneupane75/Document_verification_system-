# Import necessary modules
from django.urls import path
from citizenship import views
from utilis import file_validation, camera_validation
from django.conf import settings
from django.conf.urls.static import static

# Define URL patterns for the web application
urlpatterns = [

    # Homepage
    path('', views.index, name='index'),

    # General verification page
    path('verify/', views.verify, name='verify'),

    # ID card verification page
    path('idcard/', views.idcard, name='idcard'),

    # Endpoint to handle citizenship details submission form
    path('citizenship_details/', views.citizenship_details, name='citizenship_details'),

    # Endpoint for camera-based user validation (real-time video, etc.)
    path('validate_user/', camera_validation.validate_user, name='validate_user'),

    # Endpoint for validating uploaded citizenship documents (image, audio, etc.)
    path('citizenship_validate/', file_validation.citizenship_validate, name='citizenship_validate'),

    # Endpoint to submit ID card data (e.g. front/back photos, personal details)
    path('submit_idcard_data/', views.submit_idcard_data, name='submit_idcard_data'),

    # Endpoint to display result after validation
    path('results/', views.results, name='results'),

    # Endpoint to submit both document and real-time verification data
    path('submit_data/', views.submit_data, name='submit_data'),
]

# Serve static files in development
urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS)
