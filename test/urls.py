# from django.contrib import admin
from django.urls import path
from citizenship import views
from utilis import file_validation, camera_validation
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    
    path('', views.index, name='index'),
    path('verify/', views.verify, name='verify'),
    path('idcard/', views.idcard, name='idcard'),
    # Citizenship Details Submission
    path('citizenship_details/', views.citizenship_details, name='citizenship_details'),
    
    # Validate Video Frames and Audio Data
    path('validate_user/', camera_validation.validate_user, name='validate_user'),

    # Validate Video Frames and Audio Data
    path('citizenship_validate/', file_validation.citizenship_validate, name='citizenship_validate'),
    # path('idcard_validate/', file_validation.idcard_validate, name='idcard_validate'),
    path('submit_idcard_data/', views.submit_idcard_data, name='submit_idcard_data'),
    # path('validate_user_final/', views.validate_user_final, name='validate_user_final'),
    path('results/', views.results, name='results'),
    path('submit_data/', views.submit_data, name='submit_data'),
    # path('idcard_results/', views.idcard_results, name='idcard_results'),
    # path('validate_initial/', camera_validation.validate_initial, name='validate_initial'),
    # path('validate_challenge/', camera_validation.validate_challenge, name='validate_challenge'),
  

]
    


urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS)

