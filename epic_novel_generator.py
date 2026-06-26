#!/usr/bin/env python3
"""
Epic Novel Generator - Generate 1 Million+ Word Novels
Uses OpenAI API with chapter-based generation for long-form storytelling
"""

import os
import json
import time
from datetime import datetime
from typing import Optional, List, Dict
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


class EpicNovelGenerator:
    """Generate extremely long novels (1M+ words) by generating chapters progressively"""
    
    def __init__(self, output_dir: str = "./novels"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.word_count = 0
        self.chapters = []
        self.metadata = {}
    
    def estimate_words(self, text: str) -> int:
        """Estimate word count"""
        return len(text.split())
    
    def generate_story_structure(self, theme: str, genre: str, total_chapters: int = 100) -> Dict:
        """Generate a detailed story structure for the entire novel"""
        
        prompt = f"""
        Create a comprehensive story structure for a {genre} epic novel.
        
        Theme: {theme}
        Planned chapters: {total_chapters}
        Target word count: 1,000,000+ words
        
        Return a JSON with chapter outlines only.
        """
        
        print("📚 Generating story structure...")
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.8,
                max_tokens=4000
            )
            
            json_str = response.choices[0].message.content
            if "```json" in json_str:
                json_str = json_str.split("```json")[1].split("```")[0].strip()
            elif "```" in json_str:
                json_str = json_str.split("```")[1].split("```")[0].strip()
            
            structure = json.loads(json_str)
            self.metadata = structure
            print(f"✅ Story structure generated")
            return structure
        except:
            return self._create_fallback_structure(theme, genre, total_chapters)
    
    def _create_fallback_structure(self, theme: str, genre: str, total_chapters: int) -> Dict:
        """Create a fallback structure"""
        return {
            "title": f"The {genre} Epic",
            "genre": genre,
            "theme": theme,
            "total_chapters": total_chapters,
            "chapter_outlines": [
                {"chapter": i, "title": f"Chapter {i}", "word_count_target": 10000}
                for i in range(1, total_chapters + 1)
            ]
        }
    
    def generate_chapter(self, chapter_num: int, chapter_outline: Dict) -> str:
        """Generate a single chapter"""
        
        context = f"""
        Write chapter {chapter_num} of an epic {self.metadata.get('genre', 'Fantasy')} novel.
        Target: ~10,000 words with vivid descriptions and dialogue.
        """
        
        print(f"📖 Chapter {chapter_num}...", end=" ", flush=True)
        
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": context}],
                temperature=0.85,
                max_tokens=4000
            )
            
            chapter_text = response.choices[0].message.content
            words = self.estimate_words(chapter_text)
            self.word_count += words
            
            print(f"✅ ({words} words, Total: {self.word_count:,})")
            return chapter_text
        except Exception as e:
            print(f"❌ Error")
            return f"[Error generating chapter {chapter_num}]"
    
    def generate_epic_novel(self, theme: str, genre: str, total_chapters: int = 100):
        """Generate an entire epic novel"""
        
        print("\n" + "=" * 80)
        print("🌟 EPIC NOVEL GENERATOR - 1 MILLION WORD EPIC")
        print("=" * 80 + "\n")
        
        start_time = time.time()
        structure = self.generate_story_structure(theme, genre, total_chapters)
        
        print(f"\n📚 Target Words: {total_chapters * 10000:,}")
        print(f"📊 Total Chapters: {total_chapters}\n")
        print("=" * 80)
        print("GENERATING CHAPTERS")
        print("=" * 80 + "\n")
        
        for i in range(total_chapters):
            try:
                chapter_outline = structure['chapter_outlines'][i] if i < len(structure['chapter_outlines']) else {"title": f"Chapter {i+1}"}
                chapter_text = self.generate_chapter(i + 1, chapter_outline)
                
                self.chapters.append({
                    "chapter": i + 1,
                    "title": chapter_outline.get('title', f'Chapter {i+1}'),
                    "content": chapter_text
                })
                
                if (i + 1) % 10 == 0:
                    self._save_progress(structure, i + 1)
                    print(f"💾 Progress saved\n")
                
                time.sleep(0.5)
            except:
                continue
        
        elapsed_time = time.time() - start_time
        self._save_complete_novel(structure, elapsed_time)
        
        print("\n" + "=" * 80)
        print("✅ NOVEL GENERATION COMPLETE!")
        print("=" * 80)
        print(f"Total Words: {self.word_count:,}")
        print(f"Total Chapters: {len(self.chapters)}")
        print(f"Time: {elapsed_time/3600:.2f} hours")
    
    def _save_progress(self, structure: Dict, chapters_done: int):
        """Save progress"""
        os.makedirs(self.output_dir, exist_ok=True)
        progress_file = os.path.join(self.output_dir, "progress.json")
        with open(progress_file, 'w') as f:
            json.dump({"chapters": chapters_done, "words": self.word_count}, f)
    
    def _save_complete_novel(self, structure: Dict, elapsed_time: float):
        """Save the complete novel"""
        os.makedirs(self.output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(self.output_dir, f"novel_{timestamp}.txt")
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write(f"EPIC NOVEL\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"Total Words: {self.word_count:,}\n")
            f.write(f"Total Chapters: {len(self.chapters)}\n")
            f.write(f"Generated: {datetime.now().isoformat()}\n\n")
            
            for chapter in self.chapters:
                f.write(f"\n{chapter['title']}\n")
                f.write("=" * 40 + "\n\n")
                f.write(chapter['content'])
                f.write("\n\n")
        
        print(f"💾 Saved to: {filename}")


def main():
    """Main entry point"""
    
    print("\n🎯 Epic Novel Generator\n")
    
    theme = input("Enter the main theme: ").strip() or "A hero's journey"
    genre = input("Enter the genre: ").strip() or "Fantasy"
    chapters = input("Number of chapters (default 100): ").strip()
    chapters = int(chapters) if chapters.isdigit() else 100
    
    print(f"\nTheme: {theme}")
    print(f"Genre: {genre}")
    print(f"Chapters: {chapters}")
    print(f"Target: {chapters * 10000:,} words\n")
    
    if input("Proceed? (y/n): ").lower() != 'y':
        return
    
    generator = EpicNovelGenerator()
    generator.generate_epic_novel(theme=theme, genre=genre, total_chapters=chapters)


if __name__ == "__main__":
    main()
