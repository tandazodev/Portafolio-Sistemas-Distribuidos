# APE 08. Sincronización de relojes

Algoritmos de Cristian, Berkeley, Lamport y vectores de tiempo.

Informe: [`APE08_Informe_Ariel_Tandazo.pdf`](APE08_Informe_Ariel_Tandazo.pdf) · Repositorio original: [APE_08_Distribuidos](https://github.com/tandazodev/APE_08_Distribuidos)

Python 3.10+ (solo biblioteca estandar) y Wireshark (dumpcap/tshark).

En Ubuntu, instalar tshark y permitir la captura sin root (después hay que cerrar sesión y volver a entrar):

    sudo apt install tshark
    sudo dpkg-reconfigure wireshark-common   # responder "Sí"
    sudo usermod -aG wireshark $USER

## Demo en una sola PC (5 procesos, 127.0.0.10 a 127.0.0.14)
    python ejecutar_demo.py      # ejecuta y captura; sobrescribe logs/ y capturas/
    python analizar.py           # calcula resultados.json

## En la LAN de la guia (192.168.1.10 a 192.168.1.14)
Capturar con Wireshark en la interfaz Ethernet y permitir Python en el firewall.
Arrancar primero los nodos que escuchan:

    Cristian:  PC1:     python cristian.py --pc 1 --red lan
               PC2-PC5: python cristian.py --pc N --red lan --desfase -300
    Berkeley:  PC2-PC5: python berkeley.py --pc N --red lan --desfase 300
               PC1:     python berkeley.py --pc 1 --red lan
    Lamport:   todos:   python lamport.py --pc N --red lan
    Vectores:  todos:   python vectores.py --pc N --red lan   (PC3 y PC4 primero)

El desfase es virtual: no se cambia la hora de Windows. Los nodos que escuchan
terminan con Ctrl+C. No usar --emular en la LAN: la latencia ya es real.

Filtros de Wireshark: udp.port == 15001 (Cristian), 15002 (Berkeley),
15003 (Lamport), 15004 (Vectores), port 15005 (UDP/TCP).
