# TP1: File Transfer Protocol (UDP)

Este proyecto implementa una aplicación de transferencia confiable de archivos sobre UDP, utilizando los protocolos **Stop & Wait** y **Go-Back-N**.

## Integrantes

Martino Nervi, Lucca Margiotta, Felipe Fialayre e Ingacio Politti. 

## Requisitos
* Python 3.x

## Manual de Uso

Para ver el manual de uso de cada ejecutable, desde la carpeta `src/`, ejecutar:
```bash
python3 <nombre_archivo> -h
```


## Ejecución del Servidor
Desde la carpeta `src/`, ejecutar:
```bash
python3 start-server.py -H <IP> -p <PUERTO> -s <CARPETA_STORAGE>
```
## Ejecución Upload

Desde la carpeta `src/`, ejecutar:
```bash
python3 upload.py -H <IP> -p <PUERTO> -s <ORIGEN> -n <NOMBRE_DESTINO> -r <saw|gbn>
```

## Ejecución Download

Desde la carpeta `src/`, ejecutar:
```bash
python3 download.py -H <IP> -p <PUERTO> -n <NOMBRE_ARCHIVO> -d <DESTINO_LOCAL> -r <saw|gbn>
```