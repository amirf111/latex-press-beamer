#!/usr/bin/env python3
"""
Ejemplo de uso del conversor Beamer a Manim

Este script muestra cómo usar el conversor programáticamente.
"""

from beamer_to_manim import BeamerToManimConverter

# Ejemplo 1: Conversión básica
print("="*60)
print("EJEMPLO 1: Conversión básica de toda la presentación")
print("="*60)

converter = BeamerToManimConverter(
    tex_file="probabilidad_condicional.tex",
    output_dir="./ejemplo1_output"
)

# Usar configuración por defecto
converter.convert()


# Ejemplo 2: Configuración personalizada
print("\n" + "="*60)
print("EJEMPLO 2: Conversión con configuración personalizada")
print("="*60)

converter2 = BeamerToManimConverter(
    tex_file="probabilidad_condicional.tex",
    output_dir="./ejemplo2_output"
)

# Configurar calidad alta y mayor duración
converter2.set_config(
    quality='production_quality',
    resolution='1080p',
    fps=60,
    duration_per_slide=12
)

# Convertir solo los primeros 3 slides
converter2.convert(start_slide=1, end_slide=3)


# Ejemplo 3: Renderizar un solo slide (para pruebas)
print("\n" + "="*60)
print("EJEMPLO 3: Renderizar solo el slide #5")
print("="*60)

converter3 = BeamerToManimConverter(
    tex_file="probabilidad_condicional.tex",
    output_dir="./ejemplo3_output"
)

# Calidad baja para pruebas rápidas
converter3.set_config(
    quality='low_quality',
    duration_per_slide=5
)

# Solo el slide 5
converter3.convert(start_slide=5, end_slide=5)


# Ejemplo 4: Conversión con inspección previa
print("\n" + "="*60)
print("EJEMPLO 4: Inspección de frames antes de convertir")
print("="*60)

converter4 = BeamerToManimConverter(
    tex_file="probabilidad_condicional.tex",
    output_dir="./ejemplo4_output"
)

# Parsear sin renderizar
converter4.parse_beamer()

# Inspeccionar frames
print("\n📋 FRAMES DETECTADOS:")
for frame in converter4.frames:
    print(f"\nFrame {frame.frame_number}: {frame.title}")
    print(f"  - Tiene columnas: {frame.has_columns}")
    print(f"  - Tiene matemáticas: {frame.has_math}")
    print(f"  - Tiene código: {frame.has_code}")
    print(f"  - Es slide de título: {frame.is_title_frame}")

# Ahora decidir qué renderizar
print("\n📹 Renderizando solo frames con código...")
code_frames = [f.frame_number for f in converter4.frames if f.has_code]
print(f"Frames con código: {code_frames}")

# Renderizar cada uno individualmente
for frame_num in code_frames[:2]:  # Solo los primeros 2
    converter4.convert(start_slide=frame_num, end_slide=frame_num)


print("\n" + "="*60)
print("✅ TODOS LOS EJEMPLOS COMPLETADOS")
print("="*60)
print("\nRevisa los directorios ejemplo*_output/ para ver los videos generados.")
