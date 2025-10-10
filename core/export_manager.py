# data_viz_app/core/export_manager.py
import os
import warnings

def export_figure(fig, path, dpi=300):
    """
    Save a Matplotlib Figure to disk, choosing format by file extension.
    Supports: PNG, PDF, SVG, EPS, TIFF, JPEG/JPG.
    """
    # ensure path dir exists
    directory = os.path.dirname(path)
    if directory and not os.path.exists(directory):
        os.makedirs(directory, exist_ok=True)

    ext = os.path.splitext(path)[1].lower()

    try:
        if ext in ['.png', '.pdf', '.svg', '.eps']:
            fig.savefig(path, dpi=dpi, bbox_inches='tight')
        elif ext in ['.tif', '.tiff']:
            # TIFF commonly uses Pillow backend; pass explicit format to be safe
            # Pillow must be installed (pip install pillow)
            fig.savefig(path, dpi=dpi, bbox_inches='tight', format='tiff')
        elif ext in ['.jpg', '.jpeg']:
            # JPEG is lossy; we save with format='jpeg'
            fig.savefig(path, dpi=dpi, bbox_inches='tight', format='jpeg')
        else:
            # fallback: attempt save (matplotlib will infer)
            fig.savefig(path, dpi=dpi, bbox_inches='tight')
    except Exception as e:
        # provide helpful message for Pillow missing or other backend issues
        msg = str(e)
        if 'PIL' in msg or 'Pillow' in msg or "can't open" in msg:
            raise RuntimeError(
                "Export failed. For TIFF/JPEG exports matplotlib uses Pillow "
                "(PIL). Install it with `pip install pillow` and try again.\n"
                f"Original error: {e}"
            ) from e
        else:
            # re-raise other errors
            raise
