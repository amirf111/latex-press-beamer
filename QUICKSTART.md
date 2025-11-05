# 🚀 Inicio Rápido - Conversor Beamer a Manim

## Opción A: Google Colab (Más Fácil) ⭐ RECOMENDADO

### 3 Pasos Simples:

1. **Abre el notebook en Colab:**
   - Ve a [Google Colab](https://colab.research.google.com/)
   - Click en "Archivo" → "Cargar notebook"
   - Sube `Beamer_to_Manim_Converter.ipynb`

2. **Sube tu presentación:**
   - En la celda "PASO 1", ejecuta y sube tu archivo `.tex`
   - Si usas imágenes (logos), súbelas también

3. **Ejecuta y descarga:**
   - Ejecuta las celdas en orden (1-11)
   - Descarga tus videos del ZIP generado

**Tiempo estimado:** 10-15 minutos para una presentación completa

---

## Opción B: Ejecución Local (Avanzado)

### Instalación (una sola vez):

```bash
# 1. Instalar Manim
pip install manim

# 2. Instalar LaTeX (Ubuntu/Debian)
sudo apt-get install texlive texlive-latex-extra texlive-fonts-extra

# 3. Verificar instalación
manim --version
```

### Uso:

```bash
# Conversión básica
python beamer_to_manim.py tu_presentacion.tex

# Con opciones
python beamer_to_manim.py tu_presentacion.tex \
  --quality high \
  --output ./mis_videos \
  --duration 10

# Solo algunos slides
python beamer_to_manim.py tu_presentacion.tex --slides 1-5

# Un solo slide (para pruebas)
python beamer_to_manim.py tu_presentacion.tex --slide 3
```

---

## ⚡ Ejemplo con tu Presentación

### En Google Colab:

```python
# Después de subir probabilidad_condicional.tex:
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

### En Terminal:

```bash
python beamer_to_manim.py probabilidad_condicional.tex --quality high
```

**¡Listo!** Tus videos estarán en `./output/`

---

## 🎬 Resultados Esperados

Cada slide de tu presentación se convertirá en un video `.mp4`:

```
output/
├── videos/
│   └── 1080p60/
│       ├── slide_01.mp4  (Slide de título)
│       ├── slide_02.mp4  (Definir matriz en NumPy)
│       ├── slide_03.mp4  (Seleccionar vectores)
│       ├── ...
│       └── slide_18.mp4  (Recursos finales)
```

---

## ⚙️ Configuración Rápida

### Calidad vs Velocidad:

| Para... | Usa |
|---------|-----|
| **Pruebas rápidas** | `quality='low_quality'` + `--slide 1` |
| **Preview general** | `quality='medium_quality'` + `--slides 1-3` |
| **Video final** | `quality='high_quality'` (todos los slides) |
| **Máxima calidad** | `quality='production_quality'` |

### Duración:

```python
# Slides rápidos (5s cada uno)
converter.set_config(duration_per_slide=5)

# Slides normales (8s)
converter.set_config(duration_per_slide=8)

# Slides explicativos (12s)
converter.set_config(duration_per_slide=12)
```

---

## 🆘 Solución Rápida de Problemas

### "No module named 'manim'"
```bash
pip install manim
```

### "LaTeX Error: File not found"
- Sube todas las imágenes referenciadas (ej: `Logo_bayes3.png`)

### "No se encontraron frames"
- Verifica que tu .tex use `\begin{frame}...\end{frame}`

### Video muy largo/corto
```python
converter.set_config(duration_per_slide=10)  # Ajusta el número
```

---

## 📚 Más Información

- **Guía completa:** `README_CONVERTER.md`
- **Ejemplos de código:** `ejemplo_uso.py`
- **Documentación Manim:** [docs.manim.community](https://docs.manim.community/)

---

## ✅ Checklist de Primera Ejecución

- [ ] Instalar Manim (Colab: automático, Local: `pip install manim`)
- [ ] Tener archivo `.tex` listo
- [ ] Tener imágenes (si usa logos) en el mismo directorio
- [ ] Ejecutar conversión
- [ ] Descargar videos generados

**¡Eso es todo! 🎉**

---

**¿Primera vez?** Usa Google Colab, es más simple.

**¿Quieres personalizar?** Lee `README_CONVERTER.md` para opciones avanzadas.

**¿Problemas?** Revisa la sección de troubleshooting en el README.
