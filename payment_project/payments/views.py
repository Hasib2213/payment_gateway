from django.shortcuts import redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from sslcommerz_lib import SSLCOMMERZ
from .models import Transaction
import uuid
from django.conf import settings

@api_view(['POST'])
def initiate_payment(request):
    amount = request.data.get('amount')
    order_id = str(uuid.uuid4())
    
    # Save initial transaction
    transaction = Transaction.objects.create(order_id=order_id, amount=amount)
    
    # SSLCommerz setup
    store = {
        'store_id': settings.SSLCOMMERZ_STORE_ID,
        'store_pass': settings.SSLCOMMERZ_STORE_PASSWORD,
        'issandbox': settings.SSLCOMMERZ_IS_SANDBOX
    }
    sslc = SSLCOMMERZ(store)
    
    post_body = {}
    post_body['total_amount'] = amount
    post_body['tran_id'] = order_id  # Unique transaction ID
    post_body['success_url'] = settings.SUCCESS_URL
    post_body['fail_url'] = settings.FAIL_URL
    post_body['cancel_url'] = settings.CANCEL_URL
    post_body['cus_name'] = 'Customer Name'
    post_body['cus_email'] = 'customer@example.com'
    post_body['cus_phone'] = '017xxxxxxxx'
    post_body['cus_add1'] = 'Address'
    post_body['cus_city'] = 'City'
    post_body['cus_country'] = 'Bangladesh'
    post_body['cus_postcode'] = '1234'
    post_body['shipping_method'] = 'NO'
    post_body['num_of_item'] = 1
    post_body['product_name'] = 'Test Product'
    post_body['product_category'] = 'General'
    post_body['product_profile'] = 'general'
    post_body['value_a'] = transaction.id  # Optional custom value

    response = sslc.createSession(post_body)
    if response['status'] == 'SUCCESS':
        return JsonResponse({'redirect_url': response['GatewayPageURL']})
    return JsonResponse({'error': 'Failed to initiate payment'}, status=400)

@csrf_exempt
@api_view(['POST'])
def success(request):
    tran_id = request.POST.get('tran_id')
    transaction = Transaction.objects.get(order_id=tran_id)
    transaction.status = 'SUCCESS'  # Validate further in production
    transaction.save()
    return redirect('http://localhost:5173/success')  # Redirect to React frontend

@csrf_exempt
@api_view(['POST'])
def fail(request):
    tran_id = request.POST.get('tran_id')
    transaction = Transaction.objects.get(order_id=tran_id)
    transaction.status = 'FAILED'
    transaction.save()
    return redirect('http://localhost:5173/fail')

@csrf_exempt
@api_view(['POST'])
def cancel(request):
    tran_id = request.POST.get('tran_id')
    transaction = Transaction.objects.get(order_id=tran_id)
    transaction.status = 'CANCELLED'
    transaction.save()
    return redirect('http://localhost:5173/cancel')

@csrf_exempt
@api_view(['POST'])
def ipn(request):
    # Handle Instant Payment Notification from SSLCommerz
    tran_id = request.POST.get('tran_id')
    status = request.POST.get('status')
    if status == 'VALID':
        transaction = Transaction.objects.get(order_id=tran_id)
        transaction.status = status
        transaction.save()
    return JsonResponse({'status': 'received'})