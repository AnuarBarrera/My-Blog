# Mi Blog Personal con Django y Docker

![Python](https://img.shields.io/badge/Python-3.8+-blue?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-4.2-092E20?style=for-the-badge&logo=django&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-20.10-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Nginx](https://img.shields.io/badge/Nginx-1.18-269539?style=for-the-badge&logo=nginx&logoColor=white)

Este proyecto es mi blog personal, una plataforma que he desarrollado desde cero para compartir mis proyectos asi como un campo de pruebas para aplicar y profundizar mis conocimientos en desarrollo web moderno, seguridad y DevOps.

## ✨ Características Principales

- **Blog Dinámico:** Plataforma para la publicación de contenido personal.
- **Consola Web Interactiva:** Una terminal web funcional que utiliza **CodeMirror** para ejecutar scripts de Python de forma segura en el backend.
- **Sección de Proyectos:** Galería para mostrar otros proyectos de desarrollo.
- **CV/Historia Laboral:** Una sección que consume datos desde una base de datos **MongoDB** para mostrar mi experiencia profesional actualizada.
- **Integración con APIs Externas:** Consume datos en tiempo real para mostrar resultados deportivos.
- **Diseño Responsivo:** Interfaz adaptable a diferentes dispositivos creada con HTML5, CSS3 y JavaScript puro.

## 🛠️ Tecnologías Utilizadas

Este proyecto integra un conjunto de tecnologías modernas para asegurar un rendimiento, escalabilidad y seguridad robustos.

- **Backend:** Python, Django
- **Base de Datos:** MongoDB (conectado a Atlas a través de Djongo)
- **Frontend:** HTML5, CSS3, JavaScript (Vanilla JS), CodeMirror.js
- **Despliegue y DevOps:** Docker, Docker Compose, Nginx (como proxy inverso)
- **Seguridad:** Integración con Cloudflare para protección de DNS y reglas de firewall.

## 🏛️ Arquitectura y Buenas Prácticas

Una de las metas de este proyecto fue implementar buenas prácticas de desarrollo y arquitectura de software.

1.  **Contenerización con Docker:** Todo el entorno de desarrollo y producción (aplicación Django, base de datos, servidor web) está completamente dockerizado usando `docker-compose`, garantizando consistencia y facilitando el despliegue.
2.  **Servidor Web con Nginx:** Se utiliza Nginx como proxy inverso para gestionar las peticiones HTTP, servir archivos estáticos de manera eficiente y añadir una capa de seguridad.
3.  **Gestión de Secretos:** Las claves de API, contraseñas y otros datos sensibles se gestionan de forma segura a través de variables de entorno con un archivo `.env`, que está excluido del control de versiones. Se proporciona un archivo `.env.example` como plantilla.
4.  **Seguridad:** Se han implementado prácticas de seguridad estándar como el uso de `CSRF_TRUSTED_ORIGINS`, cabeceras de seguridad, y la configuración de un túnel de Cloudflare para proteger el origen.
5.  **Código Limpio y Modular:** La estructura del proyecto sigue las convenciones de Django, separando la lógica en diferentes aplicaciones y módulos para facilitar el mantenimiento.

## 🚀 Instalación y Puesta en Marcha Local

Puedes ejecutar este proyecto en tu máquina local siguiendo estos pasos.

**Requisitos:**
- Docker
- Docker Compose

**Pasos:**

1.  **Clona el repositorio:**
    ```bash
    git clone https://github.com/tu-usuario/tu-repositorio.git
    cd tu-repositorio
    ```

2.  **Configura tus variables de entorno:**
    Copia el archivo de ejemplo y edítalo con tus propias credenciales.
    ```bash
    cp src/.env.example src/.env
    ```
    Abre `src/.env` y rellena las variables necesarias (como mínimo, la `DJANGO_SECRET_KEY`).

3.  **Construye y ejecuta los contenedores:**
    Este comando construirá las imágenes y levantará los servicios de Django y Nginx en segundo plano.
    ```bash
    docker-compose up --build -d
    ```

4.  **¡Listo!**
    Abre tu navegador y visita `http://localhost:80` (o el puerto que hayas configurado en `docker-compose.yml`).

## 📄 Licencia

Este proyecto está bajo la Licencia Apache 2.0. Puedes ver los detalles en el archivo [LICENSE](LICENSE).

## 👨‍💻 Autor

**Anuar Barrera**

- GitHub: [Anuar Barrera](https://github.com/AnuarBarrera)
- LinkedIn: [Anuar Barrera](https://www.linkedin.com/in/AnuarBarrera)
