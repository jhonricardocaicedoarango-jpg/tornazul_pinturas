from django.shortcuts import HttpResponse

from django.template  import loader

def index(request):
    return HttpResponse('hola desde mi aplicación tornazul')
    
def publicacion(request):
    return HttpResponse ('hola desde mi aplicacion: ')

def tornazul(request,id):
    return HttpResponse('ho la desde mi aplicacion tornazul')

    
