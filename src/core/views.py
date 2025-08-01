"""
  Copyright [2005] [anuar eduardo barrera yeeben]
 
 Licensed under the Apache License, Version 2.0 (the "License"); you may not use this file except in compliance with the License.
 You may obtain a copy of the License at

   http://www.apache.org/licenses/LICENSE-2.0
 
  Unless required by applicable law or agreed to in writing, software
  distributed under the License is distributed on an "AS IS" BASIS,
 WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 See the License for the specific language governing permissions and limitations under the License.
"""

from django.shortcuts import render
from django.http import JsonResponse
from .models import ResultadoDeportivo
from django.views.decorators.http import require_http_methods
import json
from django.utils import timezone
from .models import ExperienciaLaboral, Proyecto, Skill
import os
import subprocess
from django.conf import settings
from pymongo import MongoClient
from bson.objectid import ObjectId
import datetime
from dateutil import parser
from django_ratelimit.decorators import ratelimit

# Create your views here.
#View del home
def home(request):
    return render(request, 'index.html')

#Endpoint para limpiar resultados antiguos
#Views Banner Deportivo
@ratelimit(key='ip', rate='5/m', method='POST', block=True)
@require_http_methods(["POST"])
def limpiar_resultados(request):

    try:
        client = MongoClient(settings.MONGODB_URI)
        db = client['tu_base_de_datos']
        coleccion = db['resultados_deportivos']
        
        ahora = timezone.now()

        # 1. Eliminar en vivo de hace más de 3h
        filtro_en_vivo = {
            "en_vivo": True,
            "fecha": {"$lt": ahora - datetime.timedelta(hours=3)}
        }

        # 2. Eliminar próximos de hace más de 5 minutos
        filtro_proximos = {
            "estado": "pre",
            "fecha": {"$lt": ahora - datetime.timedelta(minutes=5)}
        }

        # 3. Eliminar finalizados de hace más de 3 días
        filtro_finalizados = {
            "estado": "post",
            "fecha": {"$lt": ahora - datetime.timedelta(days=3)}
        }
        
        eliminados_en_vivo = coleccion.delete_many(filtro_en_vivo).deleted_count
        eliminados_proximos = coleccion.delete_many(filtro_proximos).deleted_count
        eliminados_finalizados = coleccion.delete_many(filtro_finalizados).deleted_count
        total_eliminados = eliminados_en_vivo + eliminados_proximos + eliminados_finalizados

        return JsonResponse({
            "status": "success",
            "eliminados": {
                "en_vivo": eliminados_en_vivo,
                "proximos": eliminados_proximos,
                "finalizados": eliminados_finalizados,
                "total": total_eliminados
            }
        })

    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=500)

#Carga y consulta de la DB
@ratelimit(key='ip', rate='30/m', method='GET', block=True)
@ratelimit(key='ip', rate='10/m', method='POST', block=True)
@require_http_methods(["GET", "POST"])
def resultados_deportivos(request):
    if request.method == "POST":
        try:
            datos = json.loads(request.body)
            client = MongoClient(settings.MONGODB_URI)
            db = client['tu_base_de_datos']
            coleccion = db['resultados_deportivos']

            for resultado in datos:
                fecha_dt = parser.isoparse(resultado["fecha"])

                filtro = {
                    "deporte": resultado['deporte'],
                    "equipo_local": resultado['equipoLocal'],
                    "equipo_visitante": resultado['equipoVisitante'],
                    "fecha": fecha_dt,
                    "estado": resultado.get('estado'),
                }

                actualizacion = {
                    "$set": {
                        "resultado": resultado['resultado'],
                        "en_vivo": resultado['enVivo'],
                        "hora": resultado.get('hora', '')
                    }
                }
                
                coleccion.update_one(filtro, actualizacion, upsert=True)
                
            return JsonResponse({"status": "success"})

        except Exception as e:
            print(traceback.format_exc())
            return JsonResponse({"status": "error", "message": str(e)}, status=500)

    else:
        resultados = ResultadoDeportivo.objects.all().values(
            'deporte', 'equipo_local', 'equipo_visitante',
            'resultado', 'en_vivo', 'estado', 'fecha', 'hora'
        )

        resultados_formateados = [{
            'deporte': r['deporte'],
            'equipoLocal': r['equipo_local'],
            'equipoVisitante': r['equipo_visitante'],
            'resultado': r['resultado'],
            'enVivo': r['en_vivo'],
            'estado': r['estado'],
            'fecha': r['fecha'],
            'hora': r['hora']
        } for r in resultados]
        return JsonResponse(resultados_formateados, safe=False)

#Views CV virtual
def HistoriaLaboral(request):
    experiencias = ExperienciaLaboral.objects.order_by('-fecha_inicio')
    proyectos = Proyecto.objects.order_by('-fecha')
    skills = Skill.objects.all()

    return render(request, 'HistoriaLaboral.html', {
        'experiencias': experiencias,
        'proyectos': proyectos, 
        'skills': skills
    })

#views de la consola de proyectos

# Directorio donde están almacenados tus scripts
SCRIPTS_DIR = os.path.join(settings.BASE_DIR, 'scripts')

def get_available_scripts():
    """
    Obtiene la lista de scripts disponibles en el directorio de scripts
    """
    scripts = []
    # Listamos los scripts de Python (*.py) y JavaScript (*.js)
    for file in os.listdir(SCRIPTS_DIR):
        if file.endswith('.py') or file.endswith('.js'):
            scripts.append({
                'name': file,
                'type': 'python' if file.endswith('.py') else 'javascript'
            })
    return scripts

def console_view(request):
    """
    Vista principal que muestra la consola interactiva
    """
    scripts = get_available_scripts()
    context = {'scripts': scripts}
    template_name = 'consola.html' # Nombre del template a renderizar

   # Renderizar
    response = render(request, template_name, context)
    return response

@ratelimit(key='ip', rate='10/m', method='POST', block=True)
def execute_script(request):
    """
    Endpoint para ejecutar scripts desde la consola
    """

    if request.method == 'POST':
        data = json.loads(request.body)
        command = data.get('command', '')
        
        # Verificamos si el comando es para ejecutar un script
        if command.startswith('run '):
            script_name = command[4:].strip()  # Extrae el nombre del script
            
            # Verificamos que el script exista
            script_path = os.path.join(SCRIPTS_DIR, script_name)
            
            if not os.path.abspath(script_path).startswith(os.path.abspath(SCRIPTS_DIR)):
              return JsonResponse({'output': 'Acceso no permitido a este script.'})
              
            if not os.path.exists(script_path):
                return JsonResponse({'output': f'Error: El script "{script_name}" no existe.'})
            
            # Ejecutamos el script según su tipo
            if script_name.endswith('.py'):
                try:
                    # Ejecutar script de Python
                    result = subprocess.run(['python', script_path], 
                                           capture_output=True, 
                                           text=True)
                    output = result.stdout
                    if result.stderr:
                        output += f"\nError: {result.stderr}"
                except Exception as e:
                    output = f"Error al ejecutar el script: {str(e)}"
             
            return JsonResponse({'output': output})
        
        # Si no es un comando para ejecutar script, podemos manejar otros comandos
        elif command == 'list':
            # Comando para listar los scripts disponibles
            scripts = get_available_scripts()
            output = "Scripts disponibles:\n"
            for script in scripts:
                output += f"- {script['name']} ({script['type']})\n"
            return JsonResponse({'output': output})
        
        elif command == 'help':
            # Comando de ayuda
            output = """Comandos disponibles:
- run <script_name>: Ejecuta el script especificado
- list: Muestra la lista de scripts disponibles
- help: Muestra esta ayuda
- clear: limpia la consola
"""
            return JsonResponse({'output': output})
        
        else:
            return JsonResponse({'output': f'Comando desconocido: {command}\nEscribe "help" para ver los comandos disponibles.'})
    
    return JsonResponse({'output': 'Método no permitido'}, status=405)
    
#politica de privacidad
def politica_privacidad(request):
  return render(request, 'AvisoPrivacidad.html')
