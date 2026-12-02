import csv
import io
import json
from datetime import datetime
from django.shortcuts import render, redirect
from django.utils import timezone

def panel_impresion(request):
    return render(request, 'impresion_sanci.html')

def diagnostico_impresion(request):
    return render(request, 'diagnostico.html')

def receipt_view(request, order_id):
    # Fetch your order details from DB here
    # Example data:
    context = {
        'order_id': order_id,
        'lines': [
            "================================",
            f"ORDER #{order_id}",
            "1x Espresso             S/ 8.00",
            "1x Croissant            S/ 9.50",
            "--------------------------------",
            "TOTAL:                 S/ 17.50",
            "================================",
        ],
        'qr_url': f"https://yourdomain.com/order/{order_id}"
    }
    return render(request, 'receipt.html', context)


def pos_view(request):
    return render(request,'pos/ticket.html')


# Data hardcodeada en memoria para pruebas rápidas
PRODUCTOS_DEMO = [
    {"id": 1, "nombre": "Café Americano", "precio": 8.50, "stock": 40},
    {"id": 2, "nombre": "Capuchino", "precio": 11.00, "stock": 25},
    {"id": 3, "nombre": "Empanada de Carne", "precio": 6.50, "stock": 18},
    {"id": 4, "nombre": "Sandwich Mixto", "precio": 12.00, "stock": 15},
    {"id": 5, "nombre": "Jugo de Naranja", "precio": 9.00, "stock": 30},
    {"id": 6, "nombre": "Alfajor Artesanal", "precio": 5.00, "stock": 50},
]

VENTAS_DEMO = [
    {
        "id": 101,
        "hora": "09:15",
        "tipo": "DETALLADA",
        "nota": "",
        "detalles": [
            {"cantidad": 2, "nombre": "Café Americano", "subtotal": 17.00},
            {"cantidad": 1, "nombre": "Empanada de Carne", "subtotal": 6.50},
        ],
        "total": 23.50,
    },
    {
        "id": 102,
        "hora": "10:40",
        "tipo": "RAPIDA",
        "nota": "Consumo rápido mostrador",
        "detalles": [],
        "total": 15.00,
    },
]


def _construir_texto_ticket(venta):
    """Formatea el ticket a 32 caracteres de ancho para rollo térmico de 58mm"""
    hoy_str = timezone.localdate().strftime("%d/%m/%Y")
    lineas = [
        "MI TIENDA POS",
        f"Ticket #{venta['id']:04d}",
        f"Fecha: {hoy_str} {venta['hora']}",
        "--------------------------------",
    ]
    if venta["tipo"] == "DETALLADA":
        for d in venta["detalles"]:
            cant = f"{d['cantidad']}x".ljust(4)
            nombre = d["nombre"][:16].ljust(16)
            sub = f"S/{d['subtotal']:.2f}".rjust(12)
            lineas.append(f"{cant}{nombre}{sub}")
    else:
        desc = (venta["nota"] or "Venta rápida")[:18].ljust(18)
        sub = f"S/{venta['total']:.2f}".rjust(10)
        lineas.append(f"1x  {desc}{sub}")

    lineas.extend([
        "--------------------------------",
        f"TOTAL:               S/ {venta['total']:.2f}",
        "¡Gracias por su compra!",
    ])
    return "\n".join(lineas)


def panel_ventas(request):
    if request.method == "POST":
        accion = request.POST.get("accion")
        siguiente_id = (max(v["id"] for v in VENTAS_DEMO) + 1) if VENTAS_DEMO else 101
        hora_actual = timezone.localtime().strftime("%H:%M")

        # 1. Registro de Venta Rápida
        if accion == "venta_rapida":
            monto_str = request.POST.get("monto", "0")
            nota = request.POST.get("nota", "").strip() or "Venta rápida"
            try:
                monto = float(monto_str)
                if monto > 0:
                    VENTAS_DEMO.insert(0, {
                        "id": siguiente_id,
                        "hora": hora_actual,
                        "tipo": "RAPIDA",
                        "nota": nota,
                        "detalles": [],
                        "total": monto,
                    })
            except ValueError:
                pass
            return redirect("panel_ventas")

        # 2. Registro de Venta Detallada
        elif accion == "venta_detallada":
            items_json = request.POST.get("items_json", "[]")
            items = json.loads(items_json)
            if items:
                detalles = []
                total_venta = 0.0
                for item in items:
                    prod_id = int(item["id"])
                    cant = int(item["cantidad"])
                    prod = next((p for p in PRODUCTOS_DEMO if p["id"] == prod_id), None)
                    if prod and cant > 0:
                        subtotal = round(prod["precio"] * cant, 2)
                        total_venta += subtotal
                        detalles.append({
                            "cantidad": cant,
                            "nombre": prod["nombre"],
                            "subtotal": subtotal,
                        })
                        if prod["stock"] >= cant:
                            prod["stock"] -= cant

                if detalles:
                    VENTAS_DEMO.insert(0, {
                        "id": siguiente_id,
                        "hora": hora_actual,
                        "tipo": "DETALLADA",
                        "nota": "",
                        "detalles": detalles,
                        "total": round(total_venta, 2),
                    })
            return redirect("panel_ventas")

    # Preparamos las ventas con su texto de ticket ya generado
    ventas_con_ticket = []
    for v in VENTAS_DEMO:
        v_copy = dict(v)
        v_copy["texto_ticket"] = _construir_texto_ticket(v)
        ventas_con_ticket.append(v_copy)

    total_dia = sum(v["total"] for v in VENTAS_DEMO)

    return render(request, "pos/panel_ventas.html", {
        "ventas_hoy": ventas_con_ticket,
        "total_dia": total_dia,
        "productos": PRODUCTOS_DEMO,
        "hoy": timezone.localdate(),
    })


def gestionar_inventario(request):
    if request.method == "POST":
        accion = request.POST.get("accion")

        # Agregar un producto
        if accion == "nuevo_producto":
            nombre = request.POST.get("nombre", "").strip()
            precio = request.POST.get("precio")
            stock = request.POST.get("stock") or 0
            if nombre and precio:
                nuevo_id = (max(p["id"] for p in PRODUCTOS_DEMO) + 1) if PRODUCTOS_DEMO else 1
                PRODUCTOS_DEMO.append({
                    "id": nuevo_id,
                    "nombre": nombre,
                    "precio": float(precio),
                    "stock": int(stock),
                })
            return redirect("gestionar_inventario")

        # Carga masiva desde texto o CSV
        elif accion == "carga_masiva":
            raw_text = request.POST.get("datos_csv", "").strip()
            archivo = request.FILES.get("archivo_csv")
            if archivo:
                raw_text = archivo.read().decode("utf-8-sig")

            reader = csv.reader(io.StringIO(raw_text))
            for row in reader:
                if len(row) >= 2:
                    nombre = row[0].strip()
                    try:
                        precio = float(row[1].strip())
                        stock = int(row[2].strip()) if len(row) >= 3 and row[2].strip() else 0
                        existente = next((p for p in PRODUCTOS_DEMO if p["nombre"].lower() == nombre.lower()), None)
                        if existente:
                            existente["precio"] = precio
                            existente["stock"] = stock
                        else:
                            nuevo_id = (max(p["id"] for p in PRODUCTOS_DEMO) + 1) if PRODUCTOS_DEMO else 1
                            PRODUCTOS_DEMO.append({
                                "id": nuevo_id,
                                "nombre": nombre,
                                "precio": precio,
                                "stock": stock,
                            })
                    except ValueError:
                        continue
            return redirect("gestionar_inventario")

    return render(request, "pos/inventario.html", {
        "productos": PRODUCTOS_DEMO
    })