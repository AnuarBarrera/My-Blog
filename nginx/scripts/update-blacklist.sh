# Variables
BLACKLIST_DIR="/etc/nginx/blacklist"
BLACKLIST_FILE="$BLACKLIST_DIR/blocked_ips.conf"
ACCESS_LOG="/var/log/nginx/access.log"  # Asegúrate que sea la ruta correcta en tu contenedor
TEMP_IP_LIST="/tmp/suspicious_ips.txt"

# Crear el directorio de la blacklist si no existe
mkdir -p $BLACKLIST_DIR

# Borrar el archivo temporal anterior si existe
rm -f $TEMP_IP_LIST

# Buscar IPs con intentos de path traversal (../) y contarlas
grep "\.\." $ACCESS_LOG | awk '{print $1}' | sort | uniq -c | awk '$1 >= 3 {print $2}' > $TEMP_IP_LIST

# Encabezado del archivo blacklist
cat > $BLACKLIST_FILE << EOF
# Archivo generado automáticamente
# IPs bloqueadas por intentos sospechosos (path traversal)

map \$remote_addr \$blocked_ip {
    default 0;
EOF

# Agregar IPs bloqueadas
if [ -s $TEMP_IP_LIST ]; then
    while read -r ip; do
        echo "    $ip 1;" >> $BLACKLIST_FILE
    done < $TEMP_IP_LIST
else
    echo "    # No se detectaron IPs sospechosas en esta ejecución." >> $BLACKLIST_FILE
fi

# Cerrar el bloque map
echo "}" >> $BLACKLIST_FILE

# Recargar nginx para aplicar cambios
nginx -s reload
if nginx -s reload; then
  echo "Nginx recargado exitosamente."
else
  echo "Error: Fallo al recargar Nginx. Código de salida: $?" >&2
fi

# Limpiar archivos temporales
rm -f $TEMP_IP_LIST

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Actualización completada: $(wc -l < $BLACKLIST_FILE) IPs bloqueadas."
