from docling.document_converter import DocumentConverter
import os
from typing import Dict, Any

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
            
        # Extract images (flowcharts, etc.)
        # Note: Docling image extraction logic varies by version, 
        # using a general approach for the skeleton.
        image_paths = []
        for i, node in enumerate(result.document.pages):
            # Skeleton logic for extracting images from nodes
            pass
            
        return {
            "status": "success",
            "markdown": md_content,
            "md_path": md_path,
            "session_dir": session_dir,
            "tables_count": len(result.document.tables) if hasattr(result.document, 'tables') else 0,
            "image_paths": image_paths
        }

docling_service = DoclingService()
