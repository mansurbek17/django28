from django.db import *



from ..models import *


class NewsFotos(models.Model):
    title = models.CharField(max_length=500)
    image = models.ImageField(upload_to='news')



class News(models.Model):
    title = models.CharField(max_length=500)
    date = models.DateField(null=True, blank=True   )
    count = models.IntegerField(default=0)
    images = models.ManyToManyField(NewsFotos , related_name='images')
    descriptions = models.CharField(max_length=500 , null=True, blank=True) 

    def __str__(self):
        return self.title
