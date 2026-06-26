# Epic Novel Generator 📚

Generate 1 million+ word epic novels using OpenAI API.

## Features

- 🎯 Generate 100+ chapters automatically
- 📖 ~10,000 words per chapter
- 🤖 Uses OpenAI GPT-4o-mini for high-quality content
- 💾 Auto-saves progress
- 📊 Detailed metadata tracking
- 🎨 Customizable themes and genres

## Installation

```bash
pip install -r requirements.txt
```

## Setup

1. Get an OpenAI API key from https://platform.openai.com/api-keys
2. Set environment variable:

```bash
export OPENAI_API_KEY="your-api-key-here"
```

Or create a `.env` file:
```
OPENAI_API_KEY=your-api-key-here
```

## Usage

```bash
python epic_novel_generator.py
```

Then follow the interactive prompts:
- Enter main theme
- Choose genre (Fantasy, SciFi, Romance, etc.)
- Specify number of chapters

## Example

```python
from epic_novel_generator import EpicNovelGenerator

generator = EpicNovelGenerator()
generator.generate_epic_novel(
    theme="A young wizard's rise to power",
    genre="Fantasy",
    total_chapters=100
)
```

## Output

The generator creates:
- `novel_YYYYMMDD_HHMMSS.txt` - Complete novel
- `progress.json` - Generation progress tracking

## Estimated Costs

- 100 chapters (~1M words): $15-25 USD
- Time: 3-5 hours

## Tips

- Start with 10-20 chapters to test
- Use descriptive themes for better results
- Check progress.json to monitor generation
- Novel files are UTF-8 encoded

## License

MIT
