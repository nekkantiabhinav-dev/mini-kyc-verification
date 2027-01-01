from rest_framework import serializers
from customers.models import Customer

class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ["id", "name", "dob"]

class DocumentUploadSerializer(serializers.ModelSerializer):
    pan=serializers.ImageField(required=True) #required field
    aadhaar=serializers.ImageField(required=True) #required field
    photo=serializers.ImageField(required=True) #required field
    class Meta:
        model = Customer
        fields = ["pan", "aadhaar", "photo"]
