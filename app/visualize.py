"""Pictures of the tasks for the /visualize.png route

Each function returns the bytes of one PNG file. Nothing is written to disk.
"""
import io
import os
import re
from collections import Counter

import matplotlib
import squarify
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
from wordcloud import WordCloud

WIDTH = 800
HEIGHT = 600
COLORS = ("#8ecae6", "#ffb703", "#b5e48c", "#f4a6a6", "#cdb4db")
NO_TAG_LABEL = "без тега"
NO_TASKS_TEXT = "Нет задач"
NO_WORDS_TEXT = "Нет слов"
# DejaVu Sans comes with matplotlib and has Cyrillic letters, so Russian text is drawn correctly
FONT_PATH = os.path.join(matplotlib.get_data_path(), "fonts", "ttf", "DejaVuSans.ttf")
# a word is a run of letters or digits, so an underscore is not part of a word
WORD_PATTERN = re.compile(r"[^\W_]+")


def treemap_png(counts):
    """Treemap of the tasks by tag: the area of a rectangle is the number of its tasks
    """
    if not counts:
        return message_png(NO_TASKS_TEXT)
    # squarify needs the sizes in descending order
    items = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    sizes = squarify.normalize_sizes([count for _, count in items], WIDTH, HEIGHT)
    rectangles = squarify.squarify(sizes, 0, 0, WIDTH, HEIGHT)

    figure = _new_figure()
    axes = figure.add_axes((0, 0, 1, 1))
    axes.set_xlim(0, WIDTH)
    axes.set_ylim(0, HEIGHT)
    axes.axis("off")
    for index, ((tag, count), rect) in enumerate(zip(items, rectangles)):
        axes.add_patch(Rectangle((rect["x"], rect["y"]), rect["dx"], rect["dy"],
            facecolor=COLORS[index % len(COLORS)], edgecolor="white", linewidth=3))
        axes.text(rect["x"] + rect["dx"] / 2, rect["y"] + rect["dy"] / 2,
            f"{tag}\n{count}", ha="center", va="center", fontsize=20)
    return _figure_png(figure)


def word_cloud_png(details):
    """Word cloud of the words in the task details: a word that appears more often is drawn larger
    """
    counts = Counter()
    for text in details:
        counts.update(WORD_PATTERN.findall(text.lower()))
    if not counts:
        return message_png(NO_WORDS_TEXT)
    cloud = WordCloud(width=WIDTH, height=HEIGHT, background_color="white", font_path=FONT_PATH)
    cloud.generate_from_frequencies(counts)
    buffer = io.BytesIO()
    cloud.to_image().save(buffer, format="PNG")
    return buffer.getvalue()


def message_png(text):
    """Picture with one line of text, shown when there is nothing to draw
    """
    figure = _new_figure()
    figure.text(0.5, 0.5, text, ha="center", va="center", fontsize=28)
    return _figure_png(figure)


def _new_figure():
    """Figure drawn into memory with Agg; pyplot keeps global state, so it is not used
    """
    figure = Figure(figsize=(WIDTH / 100, HEIGHT / 100), dpi=100, facecolor="white")
    FigureCanvasAgg(figure)
    return figure


def _figure_png(figure):
    """PNG bytes of a figure
    """
    buffer = io.BytesIO()
    figure.savefig(buffer, format="png")
    return buffer.getvalue()
