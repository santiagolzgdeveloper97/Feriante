from django.urls import path
from . import views

urlpatterns = [
    path('', views.panel_ventas, name='panel_ventas'),
    path('inventario/', views.gestionar_inventario, name='gestionar_inventario'),
    #path('', views.panel_impresion, name='panel_impresion'),
    #path('diagnostico', views.diagnostico_impresion, name='diagnostico_impresion'),
    #path('ticket/<int:order_id>/', views.receipt_view, name='receipt_view'),
    path('pos', views.pos_view, name='pos_view'),
]