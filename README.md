# SACquin
Robot Llevador de Mateolis Con Algoritmos de Seguimiento de Lineas

## Notas de hardware

- Alimentar motores y ESP32 desde la misma fuente solo si la fuente soporta los
  picos de arranque de los motores. Para dos motores DC chicos, 5 V 1 A suele
  ser poco; 5 V 2 A es el minimo razonable y puede seguir quedando justo.
- No alimentar los motores desde el pin 5V del ESP32.
- Usar ramas separadas desde la fuente: una hacia el ESP32 y otra hacia el
  driver de motores. Todas las tierras deben estar unidas (GND comun).
- Agregar un capacitor electrolitico grande cerca del driver de motores
  (por ejemplo 470 uF a 1000 uF) y capacitores chicos cerca de la logica si hay
  resets o lecturas inestables.
- La placa actual usa GPIO12 y GPIO5. Como son pines de arranque del ESP32,
  conviene revisar que el sensor/driver no los fuercen a un nivel incorrecto
  durante el encendido. Si el ESP32 no arranca, probar encender con motores o
  sensores desconectados ayuda a confirmar este punto.
