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
    
    def generate_story_structure(
        self,
        theme: str,
        genre: str,
        total_chapters: int = 100
    ) -> Dict:
        """Generate a detailed story structure for the entire novel"""
        
        prompt = f"""
        Create a comprehensive story structure for a {genre} epic novel.
        
        Theme: {theme}
        Planned chapters: {total_chapters}
        Target word count: 1,000,000+ words
        Average words per chapter: ~10,000 words
        
        Provide a JSON response with the following structure:
        {{
            "title": "Novel title",
            "author_name": "AI Generated",
            "genre": "{genre}",
            "theme": "{theme}",
            "total_chapters": {total_chapters},
            "main_characters": [
                {{"name": "...", "role": "...", "arc": "..."}}
            ],
            "world_setting": "Detailed world description",
            "act_structure": [
                {{
                    "act": 1,
                    "chapters": "1-25",
                    "description": "..."
                }}
            ],
            "chapter_outlines": [
                {{
                    "chapter": 1,
                    "title": "...",
                    "summary": "...",
                    "key_events": ["..."],
                    "word_count_target": 10000
                }}
            ]
        }}
        
        Ensure all chapters are interconnected and build a cohesive narrative arc.
        Return ONLY valid JSON, no other text.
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
            print(f"✅ Story structure generated: {structure['title']}")
            return structure
            
        except json.JSONDecodeError as e:
            print(f"⚠️ JSON parsing error: {e}")
            return self._create_fallback_structure(theme, genre, total_chapters)
    
    def _create_fallback_structure(self, theme: str, genre: str, total_chapters: int) -> Dict:
        """Create a fallback structure if JSON parsing fails"""
        return {
            "title": f"The {genre} Epic: {theme}",
            "author_name": "AI Generated",
            "genre": genre,
            "theme": theme,
            "total_chapters": total_chapters,
            "main_characters": [
                {"name": "Protagonist", "role": "Main character", "arc": "Growth and transformation"},
                {"name": "Mentor", "role": "Guide", "arc": "Wisdom sharing"},
                {"name": "Antagonist", "role": "Opposition", "arc": "Conflict driver"}
            ],
            "world_setting": f"A richly detailed {genre} world full of mystery and adventure",
            "act_structure": [
                {"act": 1, "chapters": "1-30", "description": "Introduction and setup"},
                {"act": 2, "chapters": "31-70", "description": "Development and conflicts"},
                {"act": 3, "chapters": "71-100", "description": "Climax and resolution"}
            ],
            "chapter_outlines": [
                {
                    "chapter": i,
                    "title": f"Chapter {i}: Unfolding Events",
                    "summary": f"Development of plot point {i}",
                    "key_events": ["Major plot development"],
                    "word_count_target": 10000
                }
                for i in range(1, total_chapters + 1)
            ]
        }
    
    def generate_chapter(
        self,
        chapter_num: int,
        chapter_outline: Dict,
        previous_context: str = "",
        structure: Dict = None
    ) -> str:
        """Generate a single chapter (~10,000 words)"""
        
        context = f"""
        You are writing chapter {chapter_num} of an epic {self.metadata.get('genre', 'Fantasy')} novel.
        
        Novel Title: {self.metadata.get('title', 'The Epic Adventure')}
        Theme: {self.metadata.get('theme', 'A grand adventure')}
        
        Chapter Title: {chapter_outline.get('title', f'Chapter {chapter_num}')}
        Chapter Summary: {chapter_outline.get('summary', 'Development')}
        Target word count: {chapter_outline.get('word_count_target', 10000)} words
        
        Main Characters:
        {json.dumps(self.metadata.get('main_characters', []), indent=2)}
        
        World Setting: {self.metadata.get('world_setting', 'A mysterious world')}
        
        Key Events for this chapter:
        {', '.join(chapter_outline.get('key_events', ['Major plot development']))}
        
        {'Previous Chapter Context: ' + previous_context[:500] + '...' if previous_context else 'This is the first chapter.'}
        
        Requirements:
        1. Write approximately {chapter_outline.get('word_count_target', 10000)} words
        2. Include vivid descriptions and dialogue
        3. Develop characters and plot
        4. Maintain consistency with the world and previous events
        5. End with a compelling hook for the next chapter
        6. Use varied paragraph lengths for rhythm
        7. Include action, emotion, and introspection
        
        Begin writing the chapter immediately. Focus on storytelling quality and meeting the word count target.
        """
        
        print(f"📖 Generating Chapter {chapter_num}: {chapter_outline.get('title', '')}...", end=" ", flush=True)
        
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
            print(f"❌ Error: {e}")
            return f"[Error generating chapter {chapter_num}. Please retry.]"
    
    def generate_epic_novel(
        self,
        theme: str,
        genre: str,
        total_chapters: int = 100,
        target_words: int = 1000000,
        save_progress: bool = True
    ):
        """Generate an entire epic novel"""
        
        print("\n" + "=" * 80)
        print("🌟 EPIC NOVEL GENERATOR - 1 MILLION WORD EPIC")
        print("=" * 80 + "\n")
        
        start_time = time.time()
        
        # Step 1: Generate structure
        structure = self.generate_story_structure(theme, genre, total_chapters)
        print(f"\n📚 Novel Title: {structure['title']}")
        print(f"📊 Total Chapters: {total_chapters}")
        print(f"🎯 Target Words: {target_words:,}")
        print(f"📄 Words per Chapter: ~{target_words // total_chapters:,}\n")
        
        # Step 2: Generate chapters
        print("=" * 80)
        print("GENERATING CHAPTERS")
        print("=" * 80 + "\n")
        
        previous_context = ""
        
        for i, chapter_outline in enumerate(structure.get('chapter_outlines', [])[:total_chapters]):
            try:
                chapter_text = self.generate_chapter(
                    i + 1,
                    chapter_outline,
                    previous_context,
                    structure
                )
                
                self.chapters.append({
                    "chapter": i + 1,
                    "title": chapter_outline.get('title', f'Chapter {i+1}'),
                    "content": chapter_text
                })
                
                previous_context = chapter_text[:1000]
                
                if save_progress and (i + 1) % 10 == 0:
                    self._save_progress(structure)
                    print(f"\n💾 Progress saved ({i + 1}/{total_chapters} chapters)\n")
                
                time.sleep(1)
                
            except Exception as e:
                print(f"❌ Error generating chapter {i+1}: {e}")
                continue
        
        # Step 3: Generate conclusion
        self._generate_and_add_conclusion(structure)
        
        # Step 4: Save final novel
        elapsed_time = time.time() - start_time
        self._save_complete_novel(structure, elapsed_time)
        
        print("\n" + "=" * 80)
        print("✅ NOVEL GENERATION COMPLETE!")
        print("=" * 80)
        print(f"Total Words: {self.word_count:,}")
        print(f"Total Chapters: {len(self.chapters)}")
        print(f"Time Elapsed: {elapsed_time/3600:.2f} hours")
        print(f"Average Words/Chapter: {self.word_count // len(self.chapters) if self.chapters else 0:,}")
    
    def _generate_and_add_conclusion(self, structure: Dict):
        """Generate a concluding chapter"""
        print("\n📖 Generating Conclusion...")
        conclusion_prompt = f"""
        Write a compelling conclusion (~10,000 words) for the epic novel "{structure['title']}".
        
        The conclusion should:
        1. Resolve all major conflicts
        2. Show character transformations
        3. Provide closure while leaving room for contemplation
        4. Be emotionally resonant
        5. Maintain the novel's tone and style
        
        Write approximately 10,000 words.
        """
        
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": conclusion_prompt}],
                temperature=0.85,
                max_tokens=4000
            )
            
            conclusion = response.choices[0].message.content
            words = self.estimate_words(conclusion)
            self.word_count += words
            
            self.chapters.append({
                "chapter": len(self.chapters) + 1,
                "title": "Epilogue: The Aftermath",
                "content": conclusion
            })
            print(f"✅ Conclusion added ({words} words)")
        except Exception as e:
            print(f"⚠️ Could not generate conclusion: {e}")
    
    def _save_progress(self, structure: Dict):
        """Save progress to a temporary file"""
        progress_file = os.path.join(self.output_dir, "progress.json")
        progress_data = {
            "chapters_generated": len(self.chapters),
            "total_words": self.word_count,
            "last_updated": datetime.now().isoformat(),
            "novel_title": structure.get('title', 'Untitled'),
            "status": "In progress"
        }
        with open(progress_file, 'w', encoding='utf-8') as f:
            json.dump(progress_data, f, indent=2)
    
    def _save_complete_novel(self, structure: Dict, elapsed_time: float):
        """Save the complete novel to files"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        novel_title = structure.get('title', 'epic_novel').replace(" ", "_")
        
        # Main novel file
        novel_filename = os.path.join(self.output_dir, f"{novel_title}_{timestamp}.txt")
        
        with open(novel_filename, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write(f"{structure['title']}\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"Genre: {structure.get('genre', 'Unknown')}\n")
            f.write(f"Theme: {structure.get('theme', 'Unknown')}\n")
            f.write(f"Total Words: {self.word_count:,}\n")
            f.write(f"Total Chapters: {len(self.chapters)}\n")
            f.write(f"Generation Time: {elapsed_time/3600:.2f} hours\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 80 + "\n\n")
            
            for chapter in self.chapters:
                f.write(f"\n{'='*80}\n")
                f.write(f"{chapter['title']}\n")
                f.write(f"{'='*80}\n\n")
                f.write(chapter['content'])
                f.write("\n\n")
        
        metadata_filename = os.path.join(self.output_dir, f"{novel_title}_{timestamp}_metadata.json")
        metadata = {
            "title": structure['title'],
            "genre": structure.get('genre', 'Unknown'),
            "theme": structure.get('theme', 'Unknown'),
            "total_words": self.word_count,
            "total_chapters": len(self.chapters),
            "generation_time_hours": elapsed_time / 3600,
            "generated_at": datetime.now().isoformat()
        }
        
        with open(metadata_filename, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Novel saved to: {novel_filename}")
        print(f"📋 Metadata saved to: {metadata_filename}")


def main():
    """Main entry point"""
    
    print("\n🎯 Epic Novel Generator Configuration\n")
    
    theme = input("Enter the main theme/plot: ").strip() or "A young hero discovers an ancient prophecy"
    genre = input("Enter the genre (Fantasy/SciFi/etc): ").strip() or "Fantasy"
    chapters = input("Number of chapters (default 100): ").strip()
    chapters = int(chapters) if chapters.isdigit() else 100
    
    target_words = chapters * 10000
    
    print(f"\n📊 Configuration:")
    print(f"   Theme: {theme}")
    print(f"   Genre: {genre}")
    print(f"   Chapters: {chapters}")
    print(f"   Target Words: {target_words:,}\n")
    
    if input("Proceed? (y/n): ").lower() != 'y':
        print("Cancelled.")
        return
    
    generator = EpicNovelGenerator()
    generator.generate_epic_novel(
        theme=theme,
        genre=genre,
        total_chapters=chapters,
        target_words=target_words
    )


if __name__ == "__main__":
    main()
