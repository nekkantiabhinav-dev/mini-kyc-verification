from django.http import HttpResponse
from django.shortcuts import get_object_or_404

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from pytesseract import TesseractNotFoundError, TesseractError

from customers.models import Customer
from customers.serializers import CustomerSerializer, DocumentUploadSerializer
from customers.ocr import extract_text, extract_details
from customers.verification import generate_verification_report

import cv2

def welcome(request):
    return HttpResponse("Welcome to Mini KYC")

def health_check(request):
    return HttpResponse("Mini KYC server is running")

@api_view(['POST'])
def create_customer(request):
    serializer=CustomerSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        #return Response(serializer.data, status=201)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def verify_customer(request, customer_id):
    #customer = Customer.objects.get(id=customer_id) if id does not exist than returns server error 
    #handling the exception 
    customer = get_object_or_404(
    Customer,
    id=customer_id)
    serializer = DocumentUploadSerializer(customer, data=request.data)
    if serializer.is_valid():
        try:
            serializer.save()
        except OSError:
            return Response({
                "message": "Document storage failed",
                "customer_id": customer.id
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        try:
            pan_text = extract_text(customer.pan.path)
            pan_details = extract_details(pan_text)

            aadhaar_text = extract_text(customer.aadhaar.path)
            aadhaar_details = extract_details(aadhaar_text)

        except (TesseractNotFoundError, TesseractError, OSError):
            return Response({
                "message": "Documents saved, but OCR processing failed",
                "customer_id": customer.id
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        try:
            verification_report = generate_verification_report(
                customer,
                pan_details,
                aadhaar_details
            )
        except (cv2.error, OSError):
            return Response({
                "message": "Documents saved, but verification processing failed",
                "customer_id": customer.id
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        return Response({
            "message": "Document comparison completed",
            "customer_id": customer.id,
            "verification_report": verification_report          
        },status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




