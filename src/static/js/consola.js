document.addEventListener('DOMContentLoaded', function() {
    // Obtener referencias a los elementos del DOM
    const consoleInput = document.getElementById('console-input');
    const consoleOutput = document.getElementById('console-output');
    const scriptsList = document.getElementById('scripts-list');
    
    // Inicializar CodeMirror para la entrada
    const inputEditor = CodeMirror.fromTextArea(consoleInput, {
        mode: 'shell',
        theme: 'dracula',
        lineNumbers: true,
        autofocus: true,
        autoCloseBrackets: true,
        matchBrackets: true
    });
    
    // Inicializar CodeMirror para la salida
    const outputEditor = CodeMirror.fromTextArea(consoleOutput, {
        mode: 'text',
        theme: 'dracula',
        lineNumbers: true,
        readOnly: true,
        lineWrapping: true
    });
    
    // Configurar manejo de teclas para ejecutar comandos
    inputEditor.setOption('extraKeys', {
        'Enter': function(cm) {
            executeCommand(cm.getValue());
            cm.setValue('');
        }
    });
    
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
            // Coincide si inicia con el nombre buscado
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

const csrfToken = getCookie('csrftoken');
  
    // Función para ejecutar comandos
    function executeCommand(command) {
      
      const trimmedCommand = command.trim(); // Quita espacios al inicio/final
      
      // --- Manejo del comando 'clear' ---
      
      if (trimmedCommand.toLowerCase() === 'clear') { 
        // Si el comando es 'clear' (ignorando mayúsculas/minúsculas)
        
        // Limpia directamente el editor de SALIDA
        outputEditor.setValue(''); // Establece el contenido a vacío

        return; 
      }
      
    // --- Fin del manejo de 'clear' ---
    
    
        // Mostrar el comando en la salida
        appendToOutput('> ' + command + '\n');
    
        if (!csrfToken) {
            console.error('CSRF token not found');
            appendToOutput('Error: No se pudo obtener el token CSRF\n');
            return;
        }
        fetch('/execute-script/', {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrfToken,
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify({ command: command }),
        })
        .then(response => {
            console.log('Response status:', response.status);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            appendToOutput(data.output + '\n');
        })
        .catch(error => {
            console.error('Error:', error);
	    if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
            appendToOutput('El servidor tardó demasiado. Intenta de nuevo en unos segundos.');
            }
        });
    }

    // Función para agregar texto a la salida
    function appendToOutput(text) {
        const doc = outputEditor.getDoc();
        const lastLine = doc.lastLine();
        const lastPos = {
            line: lastLine,
            ch: doc.getLine(lastLine).length
        };
        doc.replaceRange(text, lastPos);
        outputEditor.scrollIntoView({line: doc.lastLine() + 1, ch: 0});
    }
    
    // Manejar clics en la lista de scripts
    if (scriptsList) {
        scriptsList.addEventListener('click', function(e) {
            if (e.target && e.target.nodeName === 'LI') {
                const scriptName = e.target.getAttribute('data-script');
                inputEditor.setValue('run ' + scriptName);
                inputEditor.focus();
            }
        });
    }
});
