from django.urls import path

from . import views

urlpatterns = [
    path('health/', views.health),
    path('designs/', views.DesignListView.as_view()),
    path('designs/<str:design_id>', views.DesignDetailView.as_view()),
    path('reference/',views.ReferenceCarsView.as_view()),
    path("parameters/", views.parameters),
    path("predict/", views.predict),
    path('similar/', views.similar_designs),
]