#!/usr/bin/env python3
"""
Conversor de Beamer a Manim - Script Standalone

Convierte presentaciones LaTeX Beamer en videos animados usando Manim.

Uso:
    python beamer_to_manim.py presentacion.tex
    python beamer_to_manim.py presentacion.tex --quality high --output ./videos
    python beamer_to_manim.py presentacion.tex --slides 1-5
    python beamer_to_manim.py presentacion.tex --slide 3

Autor: Claude Code
Versión: 1.0
Fecha: 2025-11-05
"""

import re
import os
import sys
import argparse
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

try:
    from manim import *
except ImportError:
    print("❌ Error: Manim no está instalado.")
    print("   Instala con: pip install manim")
    sys.exit(1)


# ============================================================================
# Estructuras de Datos
# ============================================================================

@dataclass
class BeamerFrame:
    """Representa un frame individual de Beamer"""
    frame_number: int
    title: str
    content: str
    raw_content: str
    has_columns: bool = False
    has_math: bool = False
    has_code: bool = False
    is_title_frame: bool = False


@dataclass
class CodeBlock:
    """Representa un bloque de código"""
    language: str
    code: str
    line_numbers: bool = False


@dataclass
class MathEquation:
    """Representa una ecuación matemática"""
    latex: str
    is_inline: bool = False


@dataclass
class ColumnContent:
    """Representa contenido en columnas"""
    left_column: str
    right_column: str
    left_width: float = 0.5
    right_width: float = 0.5


# ============================================================================
# Parser de Beamer
# ============================================================================

class BeamerParser:
    """Parser para archivos Beamer LaTeX"""

    def __init__(self, tex_file: str):
        self.tex_file = tex_file
        self.content = ""
        self.frames: List[BeamerFrame] = []
        self.document_title = ""
        self.document_subtitle = ""
        self.colors = self._extract_colors()

    def _extract_colors(self) -> Dict[str, str]:
        """Extrae definiciones de colores del documento"""
        colors = {
            'background': '#000000',
            'text': '#F0F0F0',
            'accent1': '#64B4FF',
            'accent2': '#96FF96',
            'accent3': '#FFB464'
        }
        return colors

    def load_file(self) -> bool:
        """Carga el archivo .tex"""
        try:
            with open(self.tex_file, 'r', encoding='utf-8') as f:
                self.content = f.read()
            return True
        except FileNotFoundError:
            print(f"❌ Error: Archivo {self.tex_file} no encontrado")
            return False
        except Exception as e:
            print(f"❌ Error al leer archivo: {e}")
            return False

    def extract_metadata(self):
        """Extrae título y subtítulo del documento"""
        title_match = re.search(r'\\title\{([^}]+)\}', self.content)
        if title_match:
            self.document_title = title_match.group(1)

        subtitle_match = re.search(r'\\subtitle\{([^}]+)\}', self.content)
        if subtitle_match:
            self.document_subtitle = subtitle_match.group(1)

    def extract_frames(self):
        """Extrae todos los frames del documento Beamer"""
        # Patrón para encontrar frames (incluyendo fragile para código)
        frame_pattern = r'\\begin\{frame\}(?:\[fragile\])?\s*(?:\\frametitle\{([^}]*)\})?\s*(.*?)\\end\{frame\}'

        matches = re.finditer(frame_pattern, self.content, re.DOTALL)

        frame_count = 0
        for match in matches:
            frame_count += 1
            title = match.group(1) if match.group(1) else ""
            content = match.group(2).strip()

            # Detectar si es frame de título
            is_title = 'titlepage' in content

            # Detectar características del frame
            has_columns = '\\begin{columns}' in content
            has_math = bool(re.search(r'\$.*?\$|\\\\[.*?\\\\]|\\begin\{.*?matrix\}', content, re.DOTALL))
            has_code = '\\begin{minted}' in content or '\\begin{lstlisting}' in content

            frame = BeamerFrame(
                frame_number=frame_count,
                title=title,
                content=content,
                raw_content=match.group(0),
                has_columns=has_columns,
                has_math=has_math,
                has_code=has_code,
                is_title_frame=is_title
            )

            self.frames.append(frame)

        print(f"✅ Extraídos {len(self.frames)} frames")
        return self.frames

    def parse(self) -> List[BeamerFrame]:
        """Ejecuta el proceso completo de parsing"""
        if not self.load_file():
            return []

        self.extract_metadata()
        self.extract_frames()

        print(f"📄 Título: {self.document_title}")
        print(f"📄 Subtítulo: {self.document_subtitle}")

        return self.frames


# ============================================================================
# Extractor de Contenido
# ============================================================================

class ContentExtractor:
    """Extrae diferentes tipos de contenido de un frame"""

    @staticmethod
    def extract_code_blocks(content: str) -> List[CodeBlock]:
        """Extrae bloques de código (minted, lstlisting)"""
        code_blocks = []

        # Buscar bloques minted
        minted_pattern = r'\\begin\{minted\}\{([^}]+)\}\s*(.*?)\\end\{minted\}'
        for match in re.finditer(minted_pattern, content, re.DOTALL):
            language = match.group(1)
            code = match.group(2).strip()
            code_blocks.append(CodeBlock(language=language, code=code))

        return code_blocks

    @staticmethod
    def extract_math_equations(content: str) -> List[MathEquation]:
        """Extrae ecuaciones matemáticas"""
        equations = []

        # Ecuaciones display ($$, \[\], environments)
        display_patterns = [
            r'\$\$([^$]+)\$\$',
            r'\\\[([^\]]+)\\\]',
            r'\\begin\{((?:b|p|v)?matrix)\}(.*?)\\end\{\1\}',
            r'\\begin\{equation\*?\}(.*?)\\end\{equation\*?\}',
        ]

        for pattern in display_patterns:
            for match in re.finditer(pattern, content, re.DOTALL):
                latex = match.group(1) if len(match.groups()) == 1 else match.group(2)
                equations.append(MathEquation(latex=latex.strip(), is_inline=False))

        # Ecuaciones inline ($...$)
        inline_pattern = r'(?<!\$)\$([^$]+)\$(?!\$)'
        for match in re.finditer(inline_pattern, content):
            equations.append(MathEquation(latex=match.group(1).strip(), is_inline=True))

        return equations

    @staticmethod
    def extract_columns(content: str) -> Optional[ColumnContent]:
        """Extrae contenido de columnas"""
        if '\\begin{columns}' not in content:
            return None

        # Buscar contenido de columnas
        column_pattern = r'\\begin\{column\}\{([^}]+)\}\s*(.*?)\\end\{column\}'
        columns = re.findall(column_pattern, content, re.DOTALL)

        if len(columns) >= 2:
            left_width = ContentExtractor._parse_width(columns[0][0])
            left_content = columns[0][1].strip()
            right_width = ContentExtractor._parse_width(columns[1][0])
            right_content = columns[1][1].strip()

            return ColumnContent(
                left_column=left_content,
                right_column=right_content,
                left_width=left_width,
                right_width=right_width
            )

        return None

    @staticmethod
    def _parse_width(width_str: str) -> float:
        """Convierte ancho de columna a proporción"""
        # Extraer número de formato como 0.42\\textwidth
        match = re.search(r'([0-9.]+)', width_str)
        if match:
            return float(match.group(1))
        return 0.5

    @staticmethod
    def clean_text(text: str) -> str:
        """Limpia comandos LaTeX del texto"""
        # Remover comentarios
        text = re.sub(r'%.*?\n', '\n', text)

        # Remover comandos comunes
        text = re.sub(r'\\textbf\{([^}]+)\}', r'\1', text)
        text = re.sub(r'\\textit\{([^}]+)\}', r'\1', text)
        text = re.sub(r'\\texttt\{([^}]+)\}', r'\1', text)
        text = re.sub(r'\\emph\{([^}]+)\}', r'\1', text)

        # Remover espacios verticales
        text = re.sub(r'\\vspace\{[^}]+\}', '', text)
        text = re.sub(r'\\hspace\{[^}]+\}', '', text)

        return text.strip()


# ============================================================================
# Escena Manim
# ============================================================================

class BeamerSlideScene(Scene):
    """Escena base para slides de Beamer"""

    def __init__(self, frame: BeamerFrame, config_dict: Dict = None, **kwargs):
        super().__init__(**kwargs)
        self.frame = frame
        self.slide_config = config_dict or {}
        self.background_color = "#000000"
        self.text_color = "#F0F0F0"
        self.accent_color = "#64B4FF"
        self.duration_per_slide = self.slide_config.get('duration_per_slide', 8)

    def construct(self):
        """Construye la animación del slide"""
        # Configurar fondo
        self.camera.background_color = self.background_color

        if self.frame.is_title_frame:
            self.construct_title_slide()
        else:
            self.construct_content_slide()

    def construct_title_slide(self):
        """Construye slide de título"""
        title_text = Text(
            self.slide_config.get('title', 'Presentación'),
            font_size=48,
            color=self.text_color
        )

        subtitle_text = Text(
            self.slide_config.get('subtitle', ''),
            font_size=32,
            color=self.accent_color
        )

        subtitle_text.next_to(title_text, DOWN, buff=0.5)

        group = VGroup(title_text, subtitle_text)
        group.move_to(ORIGIN)

        # Animaciones
        self.play(FadeIn(title_text, shift=DOWN), run_time=1)
        self.play(FadeIn(subtitle_text, shift=UP), run_time=1)
        self.wait(self.duration_per_slide - 2)
        self.play(FadeOut(group), run_time=1)

    def construct_content_slide(self):
        """Construye slide de contenido"""
        # Título del slide
        if self.frame.title:
            title = Text(
                self.frame.title,
                font_size=36,
                color=self.accent_color
            )
            title.to_edge(UP, buff=0.5)
            self.play(Write(title), run_time=0.8)
        else:
            title = None

        # Extraer contenido
        extractor = ContentExtractor()

        # Verificar si tiene columnas
        if self.frame.has_columns:
            columns = extractor.extract_columns(self.frame.content)
            if columns:
                self.render_columns(columns, title)
                return

        # Renderizar contenido normal
        self.render_single_column_content(title)

    def render_columns(self, columns: ColumnContent, title):
        """Renderiza contenido en dos columnas"""
        # Columna izquierda
        left_elements = self.create_content_elements(columns.left_column)
        left_group = VGroup(*left_elements) if left_elements else VGroup()

        # Columna derecha
        right_elements = self.create_content_elements(columns.right_column)
        right_group = VGroup(*right_elements) if right_elements else VGroup()

        # Posicionar columnas
        left_group.scale(0.7)
        right_group.scale(0.7)

        left_group.to_edge(LEFT, buff=0.5)
        right_group.to_edge(RIGHT, buff=0.5)

        if title:
            left_group.next_to(title, DOWN, buff=0.8, aligned_edge=LEFT)
            right_group.next_to(title, DOWN, buff=0.8, aligned_edge=RIGHT)

        # Animaciones
        if left_group:
            self.play(FadeIn(left_group, shift=RIGHT), run_time=1)
        if right_group:
            self.play(FadeIn(right_group, shift=LEFT), run_time=1)

        self.wait(self.duration_per_slide - 2)

        # Fade out
        all_objects = VGroup(*self.mobjects)
        self.play(FadeOut(all_objects), run_time=1)

    def render_single_column_content(self, title):
        """Renderiza contenido en una sola columna"""
        elements = self.create_content_elements(self.frame.content)

        if not elements:
            self.wait(self.duration_per_slide)
            if title:
                self.play(FadeOut(title), run_time=1)
            return

        content_group = VGroup(*elements)
        content_group.scale(0.8)

        if title:
            content_group.next_to(title, DOWN, buff=0.8)
        else:
            content_group.move_to(ORIGIN)

        # Animar elementos uno por uno
        for element in elements:
            self.play(FadeIn(element, shift=UP), run_time=0.5)

        self.wait(max(self.duration_per_slide - len(elements) * 0.5 - 1, 1))

        # Fade out
        all_objects = VGroup(*self.mobjects)
        self.play(FadeOut(all_objects), run_time=1)

    def create_content_elements(self, content: str) -> List:
        """Crea elementos visuales Manim a partir del contenido"""
        elements = []
        extractor = ContentExtractor()

        # Extraer código
        code_blocks = extractor.extract_code_blocks(content)
        for code_block in code_blocks:
            try:
                code_mob = Code(
                    code=code_block.code,
                    language=code_block.language,
                    font_size=14,
                    background="window",
                    style="monokai"
                )
                elements.append(code_mob)
            except Exception as e:
                # Fallback a Text si Code falla
                code_text = Text(
                    code_block.code[:200],  # Limitar longitud
                    font="monospace",
                    font_size=14,
                    color=self.text_color
                )
                elements.append(code_text)

        # Extraer ecuaciones matemáticas (solo display)
        equations = extractor.extract_math_equations(content)
        for eq in equations:
            if not eq.is_inline:  # Solo ecuaciones display
                try:
                    # Limpiar la ecuación
                    cleaned_latex = self.clean_latex(eq.latex)
                    math_mob = MathTex(
                        cleaned_latex,
                        color=self.text_color,
                        font_size=32
                    )
                    elements.append(math_mob)
                except Exception as e:
                    # Si falla, crear texto simple
                    pass

        # Extraer texto simple
        text_content = content
        text_content = re.sub(r'\\begin\{minted\}.*?\\end\{minted\}', '', text_content, flags=re.DOTALL)
        text_content = re.sub(r'\$\$.*?\$\$', '', text_content, flags=re.DOTALL)
        text_content = re.sub(r'\\\[.*?\\\]', '', text_content, flags=re.DOTALL)
        text_content = re.sub(r'\\begin\{.*?matrix\}.*?\\end\{.*?matrix\}', '', text_content, flags=re.DOTALL)

        text_content = extractor.clean_text(text_content)

        # Extraer items de listas
        items = re.findall(r'\\item\s+([^\\]+)', text_content)
        for item in items:
            item_text = extractor.clean_text(item)
            if item_text and len(item_text) > 3:
                text_mob = Text(
                    "• " + item_text[:100],  # Limitar longitud
                    font_size=20,
                    color=self.text_color
                )
                elements.append(text_mob)

        # Organizar elementos verticalmente
        if elements:
            for i in range(1, len(elements)):
                elements[i].next_to(elements[i-1], DOWN, buff=0.3, aligned_edge=LEFT)

        return elements

    def clean_latex(self, latex: str) -> str:
        """Limpia código LaTeX para Manim"""
        # Remover comandos no soportados
        latex = re.sub(r'\\text(bf|it|tt)\{([^}]+)\}', r'\\text{\2}', latex)
        return latex.strip()


# ============================================================================
# Conversor Principal
# ============================================================================

class BeamerToManimConverter:
    """Conversor principal de Beamer a Manim"""

    def __init__(self, tex_file: str, output_dir: str = "./output"):
        self.tex_file = tex_file
        self.output_dir = output_dir
        self.parser = BeamerParser(tex_file)
        self.frames: List[BeamerFrame] = []
        self.config = {
            'quality': 'high_quality',
            'resolution': '1080p',
            'fps': 30,
            'duration_per_slide': 8,
            'title': '',
            'subtitle': ''
        }

        # Crear directorio de salida
        Path(output_dir).mkdir(parents=True, exist_ok=True)

    def parse_beamer(self) -> bool:
        """Parsea el archivo Beamer"""
        print("\n" + "="*60)
        print("📖 PARSING BEAMER FILE")
        print("="*60)

        self.frames = self.parser.parse()

        if not self.frames:
            print("❌ No se encontraron frames en el archivo")
            return False

        self.config['title'] = self.parser.document_title
        self.config['subtitle'] = self.parser.document_subtitle

        # Mostrar resumen
        print(f"\n📊 RESUMEN:")
        print(f"  Total de frames: {len(self.frames)}")
        print(f"  Frames con código: {sum(1 for f in self.frames if f.has_code)}")
        print(f"  Frames con matemáticas: {sum(1 for f in self.frames if f.has_math)}")
        print(f"  Frames con columnas: {sum(1 for f in self.frames if f.has_columns)}")

        return True

    def set_config(self, **kwargs):
        """Actualiza configuración"""
        self.config.update(kwargs)

    def render_slides(self, start_slide: int = 1, end_slide: int = None):
        """Renderiza slides individuales"""
        print("\n" + "="*60)
        print("🎥 RENDERIZANDO SLIDES")
        print("="*60 + "\n")

        if end_slide is None:
            end_slide = len(self.frames)

        # Configurar Manim
        quality_map = {
            'low_quality': 'l',
            'medium_quality': 'm',
            'high_quality': 'h',
            'production_quality': 'p'
        }
        quality_flag = quality_map.get(self.config['quality'], 'h')

        rendered_files = []

        for i in range(start_slide - 1, end_slide):
            frame = self.frames[i]
            slide_num = i + 1

            print(f"\n📹 Renderizando Slide {slide_num}/{len(self.frames)}: {frame.title}")

            # Crear escena temporal
            class TempSlide(Scene):
                def construct(inner_self):
                    scene = BeamerSlideScene(frame, self.config)
                    scene.camera = inner_self.camera
                    scene.construct()

            # Renderizar
            try:
                with tempconfig({
                    "quality": quality_flag,
                    "output_file": f"slide_{slide_num:02d}",
                    "media_dir": self.output_dir
                }):
                    scene = TempSlide()
                    scene.render()
                    rendered_files.append(scene.renderer.file_writer.movie_file_path)
                    print(f"  ✅ Slide {slide_num} renderizado")
            except Exception as e:
                print(f"  ⚠️  Error renderizando slide {slide_num}: {e}")

        return rendered_files

    def convert(self, start_slide: int = 1, end_slide: int = None) -> str:
        """Ejecuta conversión completa"""
        print("\n" + "="*60)
        print("🚀 INICIANDO CONVERSIÓN BEAMER → MANIM")
        print("="*60)

        # 1. Parsear
        if not self.parse_beamer():
            return None

        # 2. Renderizar
        rendered_files = self.render_slides(start_slide, end_slide)

        if not rendered_files:
            print("\n❌ No se renderizó ningún slide")
            return None

        print("\n" + "="*60)
        print("✅ CONVERSIÓN COMPLETADA")
        print("="*60)
        print(f"\n📁 Archivos generados en: {self.output_dir}")
        print(f"📊 Total de slides renderizados: {len(rendered_files)}")

        return rendered_files[0] if len(rendered_files) == 1 else self.output_dir


# ============================================================================
# CLI
# ============================================================================

def parse_slide_range(range_str: str) -> Tuple[int, Optional[int]]:
    """Parsea rango de slides (ej: '1-5', '3')"""
    if '-' in range_str:
        parts = range_str.split('-')
        start = int(parts[0])
        end = int(parts[1]) if parts[1] else None
        return start, end
    else:
        slide = int(range_str)
        return slide, slide


def main():
    """Función principal CLI"""
    parser = argparse.ArgumentParser(
        description='Convierte presentaciones Beamer a videos Manim',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  %(prog)s presentacion.tex
  %(prog)s presentacion.tex --quality high --output ./videos
  %(prog)s presentacion.tex --slides 1-5
  %(prog)s presentacion.tex --slide 3
  %(prog)s presentacion.tex --duration 10 --fps 60
        """
    )

    parser.add_argument(
        'tex_file',
        help='Archivo .tex de Beamer'
    )

    parser.add_argument(
        '-o', '--output',
        default='./output',
        help='Directorio de salida (default: ./output)'
    )

    parser.add_argument(
        '-q', '--quality',
        choices=['low', 'medium', 'high', 'production'],
        default='high',
        help='Calidad del video (default: high)'
    )

    parser.add_argument(
        '-r', '--resolution',
        choices=['480p', '720p', '1080p', '1440p', '2160p'],
        default='1080p',
        help='Resolución del video (default: 1080p)'
    )

    parser.add_argument(
        '-f', '--fps',
        type=int,
        default=30,
        help='FPS del video (default: 30)'
    )

    parser.add_argument(
        '-d', '--duration',
        type=int,
        default=8,
        help='Duración en segundos por slide (default: 8)'
    )

    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        '--slide',
        type=int,
        help='Renderizar solo un slide específico'
    )

    group.add_argument(
        '--slides',
        type=str,
        help='Rango de slides (ej: 1-5, 3-)'
    )

    args = parser.parse_args()

    # Determinar rango de slides
    if args.slide:
        start_slide = args.slide
        end_slide = args.slide
    elif args.slides:
        start_slide, end_slide = parse_slide_range(args.slides)
    else:
        start_slide = 1
        end_slide = None

    # Verificar que el archivo existe
    if not os.path.exists(args.tex_file):
        print(f"❌ Error: Archivo '{args.tex_file}' no encontrado")
        sys.exit(1)

    # Crear conversor
    converter = BeamerToManimConverter(
        tex_file=args.tex_file,
        output_dir=args.output
    )

    # Configurar
    quality_map = {
        'low': 'low_quality',
        'medium': 'medium_quality',
        'high': 'high_quality',
        'production': 'production_quality'
    }

    converter.set_config(
        quality=quality_map[args.quality],
        resolution=args.resolution,
        fps=args.fps,
        duration_per_slide=args.duration
    )

    # Convertir
    result = converter.convert(start_slide, end_slide)

    if result:
        print("\n✅ ¡Conversión exitosa!")
        print(f"📁 Videos en: {args.output}")
        sys.exit(0)
    else:
        print("\n❌ Error en la conversión")
        sys.exit(1)


if __name__ == "__main__":
    main()
