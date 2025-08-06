
from django.urls import path,include
from .import views

urlpatterns = [
    path('',views.contact_list,name='contact_list' ),
    path('add/',views.add_contact,name='add_contact' ),
    path('edit/ <int:pk>/',views.edit_contact,name='edit_contact' ),
    path('delete/<int:pk>/',views.delete_contact,name='delete_contact' ),
    path('login/ ',views.login_user,name='login' ),
    path('logout/ ',views.logout_user,name='logout' ),
    path('register/ ',views.register_user,name='register' ),
    path('export/', views.export_contacts_csv, name='export_contacts'),
    path('import/', views.import_contacts_csv, name='import_contacts'),
    path('export/pdf/', views.export_contacts_pdf, name='export_contacts_pdf'),

]