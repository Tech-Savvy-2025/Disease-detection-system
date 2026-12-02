from django.urls import path
from . import views
urlpatterns=[
    path("", views.home, name="home"),
    path("login/",views.login_page,name="login"),
    path("register/",views.register_page,name="register"),
    path("dashboard/",views.dashboard,name="dashboard"),
    path("add-patient/",views.add_patient,name="add_patient"),
    path("patients/",views.patient_list,name="patient_list"),
    path("delete-patient/<int:id>/",views.delete_patient,name="delete_patient"),
    path("edit-patient/<int:id>/",views.edit_patient,name="edit_patient"),
    path("predict/",views.predict_covid,name="predict"),
    path("prediction-history/",views.prediction_history,name="prediction_history"),
    path("download-pdf/",views.download_pdf, name="download_pdf"),
    path("logout/",views.logout_user,name="logout")
]