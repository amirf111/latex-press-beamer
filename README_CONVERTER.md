# Conversor de Beamer a Manim

Convierte presentaciones LaTeX Beamer en animaciones de video usando Manim Community Edition.

## 🚀 Inicio Rápido (Google Colab)

### Opción 1: Usar el Notebook de Colab (Recomendado)

1. **Abre el notebook en Google Colab:**
   - Sube el archivo `Beamer_to_Manim_Converter.ipynb` a Google Colab
   - O abre directamente desde Google Drive

2. **Ejecuta las celdas en orden:**
   - Celda 1: Instalación de dependencias (~3-5 minutos)
   - Celda 2: Importar bibliotecas
   - Celdas 3-6: Definiciones de clases (ejecutar todas)
   - Celda 7: Subir tu archivo .tex
   - Celda 8: Configurar parámetros
   - Celda 9: Ejecutar conversión
   - Celda 10: Ver videos generados
   - Celda 11: Descargar videos

3. **Listo!** Tus videos estarán en la carpeta `beamer_output/`

### Opción 2: Ejecución Local

```bash
# 1. Instalar dependencias
pip install manim

# 2. Instalar LaTeX (Ubuntu/Debian)
sudo apt-get install texlive texlive-latex-extra texlive-fonts-extra

# 3. Ejecutar el conversor (ver script standalone abajo)
python beamer_to_manim.py tu_presentacion.tex
```

## 📋 Características

### ✅ Funcionalidades Implementadas

- **Parsing de Beamer**: Extrae frames, títulos, contenido
- **Ecuaciones LaTeX**: Convierte ecuaciones matemáticas a Manim
- **Bloques de código**: Maneja `minted` y `lstlisting`
- **Columnas**: Soporte para layout de dos columnas
- **Animaciones**: Transiciones suaves entre slides
- **Configuración flexible**: Calidad, resolución, duración ajustables
- **Exportación MP4**: Videos listos para compartir

### ⚠️ Limitaciones

- **TikZ/PGFPlots**: Soporte limitado (conversión básica)
  - Los gráficos complejos pueden no convertirse correctamente
  - Para gráficos críticos, considera recrearlos manualmente en Manim

- **Overlays de Beamer**: Se simplifican
  - `\pause`, `\only`, `\onslide` no se manejan completamente

- **Macros personalizadas**: Pueden requerir ajustes manuales

- **Imágenes**: Deben estar disponibles en el mismo directorio

## ⚙️ Configuración

### Parámetros Disponibles

```python
CONFIG = {
    'quality': 'high_quality',        # low, medium, high, production
    'resolution': '1080p',            # 480p, 720p, 1080p, 1440p, 2160p
    'fps': 30,                        # Cuadros por segundo
    'duration_per_slide': 8,          # Segundos por slide
}
```

### Calidades y Tiempos de Renderizado

| Calidad | Resolución | FPS | Tiempo por slide* |
|---------|------------|-----|-------------------|
| low_quality | 480p | 15 | ~10s |
| medium_quality | 720p | 30 | ~20s |
| high_quality | 1080p | 60 | ~40s |
| production_quality | 1440p+ | 60 | ~60s+ |

*Tiempos aproximados en Google Colab

## 📖 Ejemplo de Uso

### Caso 1: Convertir toda la presentación

```python
converter = BeamerToManimConverter(
    tex_file="probabilidad_condicional.tex",
    output_dir="./output"
)

converter.set_config(
    quality='high_quality',
    duration_per_slide=8
)

converter.convert()
```

### Caso 2: Renderizar solo algunos slides (pruebas)

```python
# Solo slides 1-5
converter.convert(start_slide=1, end_slide=5)
```

### Caso 3: Renderizar un slide específico

```python
# Solo el slide #10
converter.convert(start_slide=10, end_slide=10)
```

## 🎨 Personalización

### Modificar Colores

Edita la clase `BeamerSlideScene`:

```python
class BeamerSlideScene(Scene):
    def __init__(self, frame: BeamerFrame, config_dict: Dict = None, **kwargs):
        super().__init__(**kwargs)
        # Personaliza estos colores:
        self.background_color = "#000000"  # Negro
        self.text_color = "#F0F0F0"        # Blanco humo
        self.accent_color = "#64B4FF"      # Azul
```

### Modificar Animaciones

En el método `construct_content_slide`:

```python
# Cambiar animación de entrada
self.play(FadeIn(title), run_time=0.8)
# Por:
self.play(Write(title), run_time=1.5)

# O:
self.play(GrowFromCenter(title), run_time=1.0)
```

### Añadir Efectos Personalizados

```python
def construct_content_slide(self):
    # ... código existente ...

    # Añadir efecto de onda al texto
    for element in elements:
        self.play(
            FadeIn(element, shift=UP),
            element.animate.scale(1.1).scale(1/1.1),
            run_time=0.5
        )
```

## 🔧 Solución de Problemas

### Error: "LaTeX Error: File 'Logo_bayes3.png' not found"

**Solución**: Asegúrate de subir todas las imágenes referenciadas en el .tex

```python
# En Colab, después de subir el .tex:
from google.colab import files
uploaded_images = files.upload()  # Sube el logo
```

### Error: "TypeError: 'NoneType' object is not subscriptable"

**Causa**: No se encontraron frames en el archivo

**Solución**:
- Verifica que el archivo .tex use `\begin{frame}...\end{frame}`
- Asegúrate de que el archivo se subió correctamente

### Ecuaciones no se renderizan correctamente

**Solución**: Algunas macros LaTeX pueden no ser compatibles. Simplifica:

```latex
% En lugar de:
\DeclareMathOperator{\var}{Var}
\var(X)

% Usa:
\text{Var}(X)
```

### Código no se muestra bien

**Causa**: La fuente monoespaciada puede no estar disponible

**Solución**: El conversor usa un fallback automático a `Text` con fuente monospace

### Video demasiado corto/largo

**Solución**: Ajusta `duration_per_slide`:

```python
converter.set_config(duration_per_slide=12)  # 12 segundos por slide
```

## 📊 Estructura del Proyecto

```
latex-press-beamer/
├── Beamer_to_Manim_Converter.ipynb   # Notebook principal
├── beamer_to_manim.py                # Script standalone
├── README_CONVERTER.md               # Esta guía
├── probabilidad_condicional.tex      # Ejemplo de presentación
├── Logo_bayes3.png                   # Logo de ejemplo
└── output/                           # Videos generados
    ├── videos/
    │   └── 1080p60/
    │       ├── slide_01.mp4
    │       ├── slide_02.mp4
    │       └── ...
    └── beamer_scenes.py              # Escenas generadas
```

## 🎓 Tutoriales

### Tutorial 1: Primera Conversión

1. Abre `Beamer_to_Manim_Converter.ipynb` en Colab
2. Ejecuta todas las celdas de setup (1-6)
3. Sube tu archivo .tex en la celda 7
4. Ejecuta la celda 8 (usa configuración por defecto)
5. Ejecuta la celda 9 para convertir
6. Ver el resultado en la celda 10
7. Descargar en la celda 11

### Tutorial 2: Optimizar para Pruebas Rápidas

```python
# Usa calidad baja y slides limitados para iterar rápido
converter.set_config(
    quality='low_quality',
    duration_per_slide=3
)

# Prueba solo el primer slide
converter.convert(start_slide=1, end_slide=1)
```

### Tutorial 3: Producción Final

```python
# Máxima calidad para el video final
converter.set_config(
    quality='production_quality',
    resolution='1080p',
    fps=60,
    duration_per_slide=10
)

converter.convert()  # Todos los slides
```

## 🔬 Casos de Uso Avanzados

### Concatenar todos los videos en uno solo

```bash
# Instalar ffmpeg (ya viene en Colab)
# Crear lista de archivos
ls output/videos/1080p60/slide_*.mp4 | sort > filelist.txt

# Concatenar
ffmpeg -f concat -safe 0 -i filelist.txt -c copy presentacion_completa.mp4
```

### Añadir música de fondo

```bash
ffmpeg -i presentacion_completa.mp4 -i musica.mp3 \
  -c:v copy -c:a aac -map 0:v:0 -map 1:a:0 \
  presentacion_con_musica.mp4
```

### Añadir subtítulos

Crea un archivo `subtitles.srt`:

```srt
1
00:00:00,000 --> 00:00:08,000
Slide 1: Introducción a las matrices

2
00:00:08,000 --> 00:00:16,000
Slide 2: Definir una matriz en NumPy
```

Luego:

```bash
ffmpeg -i presentacion_completa.mp4 -vf subtitles=subtitles.srt \
  presentacion_con_subs.mp4
```

## 📚 Recursos Adicionales

### Documentación

- [Manim Community Docs](https://docs.manim.community/)
- [Beamer User Guide](https://ctan.org/pkg/beamer)
- [LaTeX Math Wiki](https://en.wikibooks.org/wiki/LaTeX/Mathematics)

### Galería de Ejemplos Manim

- [Galería oficial](https://docs.manim.community/en/stable/examples.html)
- [3Blue1Brown videos](https://www.youtube.com/c/3blue1brown) (usa Manim)
- [Teorema de Bayes](https://www.youtube.com/watch?v=HZGCoVF3YvM)

### Tutoriales de Beamer

- [Overleaf Beamer Tutorial](https://www.overleaf.com/learn/latex/Beamer)
- [ShareLaTeX Beamer](https://www.sharelatex.com/learn/Beamer)

## 🤝 Contribuciones

Este proyecto es de código abierto. Las contribuciones son bienvenidas:

### Áreas de Mejora

1. **Soporte de TikZ**: Implementar parser de gráficos TikZ básicos
2. **Overlays**: Manejar `\pause`, `\only<>`, etc.
3. **Tablas**: Mejor renderizado de `tabular`
4. **Animaciones personalizadas**: Por tipo de contenido
5. **Narración automática**: Integración con TTS

### Cómo Contribuir

1. Fork el proyecto
2. Crea una rama (`git checkout -b feature/mejora`)
3. Commit tus cambios (`git commit -am 'Añadir mejora'`)
4. Push a la rama (`git push origin feature/mejora`)
5. Abre un Pull Request

## 📝 Licencia

MIT License - Siéntete libre de usar, modificar y distribuir.

## 📧 Soporte

Para preguntas, problemas o sugerencias:

- Abre un issue en el repositorio
- Consulta la sección de troubleshooting arriba
- Revisa la documentación de Manim

## 🙏 Agradecimientos

- [Manim Community](https://www.manim.community/) por la increíble biblioteca
- [3Blue1Brown](https://www.3blue1brown.com/) por inspirar el uso de Manim
- LaTeX Project por Beamer

---

**Versión**: 1.0
**Última actualización**: 2025-11-05
**Autor**: Claude Code

**¡Disfruta convirtiendo tus presentaciones Beamer en videos animados!** 🎬✨
