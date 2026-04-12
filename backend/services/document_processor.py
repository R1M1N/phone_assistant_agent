"""
Document Processing Service
Handles resumes, contracts, and other documents using AI models
"""
import asyncio
import logging
import json
import os
from typing import Dict, List, Optional, Any, Union
from pathlib import Path
from enum import Enum
from dataclasses import dataclass, asdict
import aiofiles
import aiohttp
from datetime import datetime

from ..models.ai_models import ai_manager, ModelProvider
from ..config.settings import settings


logger = logging.getLogger(__name__)


class DocumentType(Enum):
    """Supported document types"""
    RESUME = "resume"
    CONTRACT = "contract"
    LETTER = "letter"
    REPORT = "report"
    INVOICE = "invoice"
    LEGAL = "legal"
    TECHNICAL = "technical"
    GENERAL = "general"


class ProcessingMode(Enum):
    """Document processing modes"""
    SUMMARY = "summary"
    ANALYSIS = "analysis"
    EXTRACTION = "extraction"
    TRANSLATION = "translation"
    REVIEW = "review"
    INTERVIEW_PREP = "interview_prep"


@dataclass
class DocumentMetadata:
    """Document metadata"""
    filename: str
    file_size: int
    file_type: str
    upload_time: datetime
    document_type: DocumentType
    language: str
    pages: int
    confidence: float
    ocr_applied: bool


@dataclass
class DocumentProcessingResult:
    """Document processing result"""
    content: str
    summary: str
    key_points: List[str]
    entities: List[Dict[str, Any]]
    sentiment: str
    confidence: float
    processing_time: float
    suggestions: List[str]
    metadata: DocumentMetadata
    success: bool = True
    error: Optional[str] = None


class DocumentProcessor:
    """Main document processing service"""
    
    def __init__(self):
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.supported_types = settings.SUPPORTED_DOCUMENT_TYPES
        self.max_size = settings.MAX_FILE_SIZE
        
        # OCR and document models
        self.document_models = {
            "nvidia_nemotron": "nvidia/NVIDIA-Nemotron-Parse-v1.1",
            "qwen_vl_8b": "Qwen/Qwen3-VL-8B-Instruct",
            "qwen_vl_2b": "Qwen/Qwen3-VL-2B-Instruct",
            "fara_7b": "microsoft/Fara-7B"
        }
    
    async def process_document(
        self, 
        file_path: str, 
        document_type: DocumentType = DocumentType.GENERAL,
        processing_mode: ProcessingMode = ProcessingMode.SUMMARY,
        additional_instructions: str = None
    ) -> DocumentProcessingResult:
        """
        Process document with specified mode
        
        Args:
            file_path: Path to document file
            document_type: Type of document
            processing_mode: Processing mode
            additional_instructions: Custom processing instructions
            
        Returns:
            DocumentProcessingResult with analysis
        """
        
        start_time = asyncio.get_event_loop().time()
        
        try:
            # Extract text content
            text_content = await self._extract_text(file_path)
            
            # Get metadata
            metadata = await self._get_document_metadata(file_path)
            metadata.document_type = document_type
            
            # Process based on mode
            if processing_mode == ProcessingMode.SUMMARY:
                result = await self._process_summary(text_content, metadata, additional_instructions)
            elif processing_mode == ProcessingMode.ANALYSIS:
                result = await self._process_analysis(text_content, metadata, additional_instructions)
            elif processing_mode == ProcessingMode.EXTRACTION:
                result = await self._process_extraction(text_content, metadata, additional_instructions)
            elif processing_mode == ProcessingMode.REVIEW:
                result = await self._process_review(text_content, metadata, additional_instructions)
            elif processing_mode == ProcessingMode.INTERVIEW_PREP:
                result = await self._process_interview_prep(text_content, metadata, additional_instructions)
            else:
                result = await self._process_general(text_content, metadata, additional_instructions)
            
            result.processing_time = asyncio.get_event_loop().time() - start_time
            result.metadata = metadata
            
            return result
            
        except Exception as e:
            logger.error(f"Document processing failed: {e}")
            return DocumentProcessingResult(
                content="",
                summary="",
                key_points=[],
                entities=[],
                sentiment="neutral",
                confidence=0.0,
                processing_time=asyncio.get_event_loop().time() - start_time,
                suggestions=[],
                metadata=DocumentMetadata(
                    filename="", file_size=0, file_type="", 
                    upload_time=datetime.now(), document_type=document_type,
                    language="en", pages=1, confidence=0.0, ocr_applied=False
                ),
                success=False,
                error=str(e)
            )
    
    async def _extract_text(self, file_path: str) -> str:
        """Extract text from document using OCR if needed"""
        
        file_path = Path(file_path)
        file_ext = file_path.suffix.lower()
        
        try:
            if file_ext == '.pdf':
                return await self._extract_from_pdf(file_path)
            elif file_ext in ['.docx', '.doc']:
                return await self._extract_from_word(file_path)
            elif file_ext == '.txt':
                async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                    return await f.read()
            elif file_ext == '.md':
                async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                    return await f.read()
            else:
                # Try OCR for images
                return await self._ocr_document(file_path)
                
        except Exception as e:
            logger.error(f"Text extraction failed: {e}")
            # Fallback to OCR
            return await self._ocr_document(file_path)
    
    async def _extract_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF"""
        try:
            import PyPDF2
            
            text_content = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    text_content += f"\n--- Page {page_num + 1} ---\n{page_text}\n"
            
            return text_content
            
        except Exception as e:
            logger.error(f"PDF extraction failed: {e}")
            raise
    
    async def _extract_from_word(self, file_path: Path) -> str:
        """Extract text from Word documents"""
        try:
            from docx import Document
            
            doc = Document(file_path)
            text_content = ""
            
            for paragraph in doc.paragraphs:
                text_content += paragraph.text + "\n"
            
            return text_content
            
        except Exception as e:
            logger.error(f"Word document extraction failed: {e}")
            raise
    
    async def _ocr_document(self, file_path: Path) -> str:
        """Perform OCR on document using Qwen-VL"""
        
        try:
            # Convert image to base64
            import base64
            
            with open(file_path, 'rb') as f:
                image_data = f.read()
            
            image_b64 = base64.b64encode(image_data).decode()
            
            system_prompt = """
            Extract and transcribe all text from this document. 
            Provide the complete text content with proper formatting.
            If this is a resume, maintain the original structure.
            If this is a contract, preserve legal formatting.
            Return only the extracted text content.
            """
            
            # Use Qwen-VL for OCR
            response = await ai_manager.generate_response(
                prompt=f"OCR the document image and extract all text content:\n\n<image>\n{image_b64}\n</image>",
                model_provider=ModelProvider.OPENAI,
                system_prompt=system_prompt
            )
            
            if response.success:
                return response.content
            else:
                raise Exception(f"OCR failed: {response.error}")
                
        except Exception as e:
            logger.error(f"OCR failed: {e}")
            raise
    
    async def _get_document_metadata(self, file_path: str) -> DocumentMetadata:
        """Get document metadata"""
        
        file_path = Path(file_path)
        stat = file_path.stat()
        
        # Determine file type
        file_ext = file_path.suffix.lower()
        if file_ext == '.pdf':
            file_type = "PDF Document"
            pages = await self._count_pdf_pages(file_path)
        elif file_ext in ['.docx', '.doc']:
            file_type = "Word Document"
            pages = await self._count_word_pages(file_path)
        elif file_ext == '.txt':
            file_type = "Text File"
            pages = 1
        elif file_ext == '.md':
            file_type = "Markdown File"
            pages = 1
        else:
            file_type = "Image/Other"
            pages = 1
        
        return DocumentMetadata(
            filename=file_path.name,
            file_size=stat.st_size,
            file_type=file_type,
            upload_time=datetime.fromtimestamp(stat.st_ctime),
            document_type=DocumentType.GENERAL,
            language="en",  # Would detect language in production
            pages=pages,
            confidence=0.9,  # Would calculate based on extraction quality
            ocr_applied=file_ext not in ['.pdf', '.docx', '.doc', '.txt', '.md']
        )
    
    async def _count_pdf_pages(self, file_path: Path) -> int:
        """Count pages in PDF"""
        try:
            import PyPDF2
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                return len(pdf_reader.pages)
        except:
            return 1
    
    async def _count_word_pages(self, file_path: Path) -> int:
        """Estimate pages in Word document"""
        try:
            from docx import Document
            doc = Document(file_path)
            # Rough estimation based on paragraph count
            return max(1, len(doc.paragraphs) // 20)
        except:
            return 1
    
    async def _process_summary(
        self, 
        content: str, 
        metadata: DocumentMetadata, 
        instructions: str = None
    ) -> DocumentProcessingResult:
        """Process document for summary"""
        
        system_prompt = f"""
        You are an expert document analyzer. Provide a comprehensive summary of this document.
        
        Document Type: {metadata.document_type.value}
        File: {metadata.filename}
        
        Instructions: {instructions or "Provide a clear, concise summary highlighting the main points"}
        
        Return a structured response with:
        1. Executive summary (2-3 sentences)
        2. Key points (5-7 bullet points)
        3. Important entities mentioned
        4. Document tone/sentiment
        5. Action items or next steps if applicable
        """
        
        response = await ai_manager.generate_response(
            prompt=f"Analyze and summarize this document:\n\n{content}",
            system_prompt=system_prompt,
            model_provider=ModelProvider.OPENAI
        )
        
        # Parse the structured response
        parsed = await self._parse_structured_response(response.content)
        
        return DocumentProcessingResult(
            content=content,
            summary=parsed.get("summary", ""),
            key_points=parsed.get("key_points", []),
            entities=parsed.get("entities", []),
            sentiment=parsed.get("sentiment", "neutral"),
            confidence=response.tokens_used / 1000.0,  # Rough confidence measure
            processing_time=0.0,  # Will be set by caller
            suggestions=parsed.get("suggestions", []),
            metadata=metadata,
            success=True
        )
    
    async def _process_analysis(
        self, 
        content: str, 
        metadata: DocumentMetadata, 
        instructions: str = None
    ) -> DocumentProcessingResult:
        """Process document for detailed analysis"""
        
        system_prompt = f"""
        Perform a detailed analysis of this document.
        
        Document Type: {metadata.document_type.value}
        
        Provide:
        1. Detailed analysis of content
        2. Structural breakdown
        3. Key insights and findings
        4. Risk factors or concerns
        5. Recommendations
        6. Questions that need clarification
        """
        
        response = await ai_manager.generate_response(
            prompt=f"Provide detailed analysis:\n\n{content}",
            system_prompt=system_prompt,
            model_provider=ModelProvider.OPENAI
        )
        
        parsed = await self._parse_structured_response(response.content)
        
        return DocumentProcessingResult(
            content=content,
            summary=parsed.get("summary", ""),
            key_points=parsed.get("key_points", []),
            entities=parsed.get("entities", []),
            sentiment=parsed.get("sentiment", "neutral"),
            confidence=response.tokens_used / 1000.0,
            processing_time=0.0,
            suggestions=parsed.get("suggestions", []),
            metadata=metadata,
            success=True
        )
    
    async def _process_extraction(
        self, 
        content: str, 
        metadata: DocumentMetadata, 
        instructions: str = None
    ) -> DocumentProcessingResult:
        """Extract specific information from document"""
        
        if metadata.document_type == DocumentType.RESUME:
            system_prompt = """
            Extract resume information in JSON format:
            - personal_info: name, email, phone, location
            - experience: company, position, dates, responsibilities
            - education: school, degree, graduation date
            - skills: technical skills, languages, certifications
            - summary: professional summary
            
            Return as structured JSON.
            """
        else:
            system_prompt = """
            Extract key information from this document:
            - parties involved
            - dates and deadlines
            - financial information
            - obligations and commitments
            - key terms and conditions
            """
        
        response = await ai_manager.generate_response(
            prompt=f"Extract structured information:\n\n{content}",
            system_prompt=system_prompt,
            model_provider=ModelProvider.OPENAI
        )
        
        try:
            # Try to parse as JSON
            extracted_data = json.loads(response.content)
        except:
            extracted_data = {"extracted_content": response.content}
        
        return DocumentProcessingResult(
            content=content,
            summary="Extracted structured information",
            key_points=[],
            entities=extracted_data.get("entities", []),
            sentiment=extracted_data.get("sentiment", "neutral"),
            confidence=0.9,
            processing_time=0.0,
            suggestions=[],
            metadata=metadata,
            success=True
        )
    
    async def _process_review(
        self, 
        content: str, 
        metadata: DocumentMetadata, 
        instructions: str = None
    ) -> DocumentProcessingResult:
        """Review document for improvements"""
        
        system_prompt = f"""
        Review this document and provide feedback:
        
        1. Overall quality assessment
        2. Clarity and readability
        3. Structural improvements
        4. Content suggestions
        5. Grammar and style corrections
        6. Missing information
        
        Be constructive and specific.
        """
        
        response = await ai_manager.generate_response(
            prompt=f"Review this document for improvements:\n\n{content}",
            system_prompt=system_prompt,
            model_provider=ModelProvider.OPENAI
        )
        
        parsed = await self._parse_structured_response(response.content)
        
        return DocumentProcessingResult(
            content=content,
            summary=parsed.get("summary", ""),
            key_points=parsed.get("key_points", []),
            entities=[],
            sentiment=parsed.get("sentiment", "neutral"),
            confidence=0.85,
            processing_time=0.0,
            suggestions=parsed.get("suggestions", []),
            metadata=metadata,
            success=True
        )
    
    async def _process_interview_prep(
        self, 
        content: str, 
        metadata: DocumentMetadata, 
        instructions: str = None
    ) -> DocumentProcessingResult:
        """Prepare interview questions based on document"""
        
        if metadata.document_type != DocumentType.RESUME:
            # For non-resume documents, create general interview prep
            system_prompt = """
            Based on this document, create interview preparation materials:
            1. Likely interview questions
            2. Key talking points
            3. Background knowledge needed
            4. Potential concerns to address
            5. Follow-up questions
            """
        else:
            # Resume-specific interview prep
            system_prompt = """
            Based on this resume, create comprehensive interview preparation:
            
            1. Probable interview questions about:
               - Previous work experience
               - Technical skills
               - Achievements and challenges
               - Career progression
            
            2. Questions to ask the interviewer
            3. Key talking points to highlight
            4. Potential red flags to address
            5. Research suggestions for company
            """
        
        response = await ai_manager.generate_response(
            prompt=f"Create interview preparation materials:\n\n{content}",
            system_prompt=system_prompt,
            model_provider=ModelProvider.OPENAI
        )
        
        parsed = await self._parse_structured_response(response.content)
        
        return DocumentProcessingResult(
            content=content,
            summary=parsed.get("summary", ""),
            key_points=parsed.get("key_points", []),
            entities=[],
            sentiment=parsed.get("sentiment", "neutral"),
            confidence=0.9,
            processing_time=0.0,
            suggestions=parsed.get("suggestions", []),
            metadata=metadata,
            success=True
        )
    
    async def _process_general(
        self, 
        content: str, 
        metadata: DocumentMetadata, 
        instructions: str = None
    ) -> DocumentProcessingResult:
        """General document processing"""
        
        return await self._process_summary(content, metadata, instructions)
    
    async def _parse_structured_response(self, response: str) -> Dict[str, Any]:
        """Parse structured AI response"""
        
        # Simple parsing - would be more sophisticated in production
        sections = response.split('\n\n')
        
        parsed = {
            "summary": "",
            "key_points": [],
            "entities": [],
            "sentiment": "neutral",
            "suggestions": []
        }
        
        current_section = ""
        for section in sections:
            section_lower = section.lower()
            
            if "summary" in section_lower or "executive" in section_lower:
                parsed["summary"] = section.replace(/^(.*?summary|executive.*?:)/gi, "").strip()
            elif "key point" in section_lower or "bullet" in section_lower:
                # Extract bullet points
                points = [line.strip('- ').strip() for line in section.split('\n') 
                         if line.strip().startswith('-')]
                parsed["key_points"].extend(points)
            elif "suggestion" in section_lower or "recommendation" in section_lower:
                # Extract suggestions
                suggestions = [line.strip('- ').strip() for line in section.split('\n') 
                             if line.strip().startswith('-')]
                parsed["suggestions"].extend(suggestions)
            elif "sentiment" in section_lower or "tone" in section_lower:
                parsed["sentiment"] = section.split(':')[-1].strip() if ':' in section else "neutral"
        
        return parsed
    
    async def process_resume_for_interview(
        self, 
        file_path: str, 
        job_description: str = None
    ) -> Dict[str, Any]:
        """Specialized resume processing for interview preparation"""
        
        result = await self.process_document(
            file_path=file_path,
            document_type=DocumentType.RESUME,
            processing_mode=ProcessingMode.INTERVIEW_PREP
        )
        
        # Add job-specific analysis if job description provided
        if job_description:
            system_prompt = f"""
            Analyze this resume against the job description and provide:
            
            1. Match score (1-10)
            2. Relevant experience highlights
            3. Skills alignment
            4. Potential gaps or concerns
            5. Interview focus areas
            6. Recommended questions
            
            Job Description:
            {job_description}
            """
            
            response = await ai_manager.generate_response(
                prompt=f"Resume for job matching:\n\n{result.content}",
                system_prompt=system_prompt,
                model_provider=ModelProvider.OPENAI
            )
            
            # Add job analysis to result
            result.metadata.metadata = {
                **result.metadata.metadata,
                "job_analysis": response.content,
                "job_description": job_description
            }
        
        return {
            "document_result": asdict(result),
            "interview_questions": await self._generate_interview_questions(result.content),
            "talking_points": await self._extract_talking_points(result.content)
        }
    
    async def _generate_interview_questions(self, resume_content: str) -> List[str]:
        """Generate likely interview questions"""
        
        system_prompt = """
        Based on this resume, generate 10 likely interview questions.
        Cover technical skills, experience, challenges, and behavioral questions.
        Format as a numbered list.
        """
        
        response = await ai_manager.generate_response(
            prompt=f"Generate interview questions for this resume:\n\n{resume_content}",
            system_prompt=system_prompt,
            model_provider=ModelProvider.OPENAI
        )
        
        # Parse questions from response
        questions = []
        lines = response.content.split('\n')
        for line in lines:
            line = line.strip()
            if line and (line.startswith(('1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.', '10.')) or 
                        line.startswith('-')):
                questions.append(line.strip('- ').strip())
        
        return questions[:10]
    
    async def _extract_talking_points(self, resume_content: str) -> List[str]:
        """Extract key talking points from resume"""
        
        system_prompt = """
        Extract 5-7 key talking points from this resume that the candidate should emphasize.
        Focus on achievements, unique experiences, and relevant skills.
        """
        
        response = await ai_manager.generate_response(
            prompt=f"Extract key talking points:\n\n{resume_content}",
            system_prompt=system_prompt,
            model_provider=ModelProvider.OPENAI
        )
        
        # Parse talking points
        points = []
        lines = response.content.split('\n')
        for line in lines:
            line = line.strip()
            if line and line.startswith('-'):
                points.append(line.strip('- ').strip())
        
        return points[:7]


# Global document processor instance
document_processor = DocumentProcessor()