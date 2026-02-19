from docling.document_converter import DocumentConverter
import os
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class DoclingService:
    def __init__(self, output_dir: str = None):
        if output_dir is None:
            # Find backend root
            base_dir = os.path.dirname(os.path.abspath(__file__)) # services dir
            backend_dir = os.path.dirname(os.path.dirname(base_dir)) # backend root
            self.output_dir = os.path.join(backend_dir, "data", "processed")
        else:
            self.output_dir = output_dir
            
        self.converter = DocumentConverter()
        os.makedirs(self.output_dir, exist_ok=True)

    def convert_document(self, file_path: str) -> Dict[str, Any]:
        """Convert document to structured data and extract visual elements."""
        logger.info(f"Docling converting: {file_path}")
        result = self.converter.convert(file_path)
        md_content = result.document.export_to_markdown()
        
        filename = os.path.basename(file_path)
        base_name = os.path.splitext(filename)[0]
        session_dir = os.path.join(self.output_dir, base_name)
        os.makedirs(session_dir, exist_ok=True)
        
        # Save markdown
        md_path = os.path.join(session_dir, f"{base_name}.md")
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md_content)
        
        tables_count = len(result.document.tables) if hasattr(result.document, 'tables') else 0
        logger.info(f"Docling conversion complete. Tables: {tables_count}")
            
        # Extract images (flowcharts, etc.)
        image_paths = []
        for i, node in enumerate(result.document.pages):
            pass
            
        return {
            "status": "success",
            "markdown": md_content,
            "md_path": md_path,
            "session_dir": session_dir,
            "tables_count": tables_count,
            "image_paths": image_paths
        }

docling_service = DoclingService()
