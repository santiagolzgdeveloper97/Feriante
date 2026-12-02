from django.shortcuts import render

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