from django.db import models


from ..models import *


#yuqlama darajasi 

class AttendanceLeve1(models.Model):
    title = models.CharField(max_length=255)
    descriptions = models.CharField(max_length=255 , blank=True , null=True)

    def __str__(self):
        return self.title
    


#yuqlama

class Attendance(models.Model):
    leve1 = models.ForeignKey(AttendanceLeve1, on_delete=models.RESTRICT)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    student = models.ForeignKey(Student, on_delete=models.RESTRICT)
    group = models.ForeignKey(GroupStudent, on_delete=models.RESTRICT)

    def __str__(self):
        return self.leve1
    
