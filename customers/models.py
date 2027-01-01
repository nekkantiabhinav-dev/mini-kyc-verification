from django.db import models

# Create your models here.
#Defines Database Structures
class Customer(models.Model):
    name=models.CharField(max_length=100)
    dob=models.DateField()
    pan=models.ImageField(upload_to='pan/',blank=True)
    aadhaar=models.ImageField(upload_to='aadhaar/',blank=True)
    photo=models.ImageField(upload_to='photos/',blank=True)

