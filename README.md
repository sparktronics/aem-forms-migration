# AEM Forms Migration Skill

A Claude AI skill for migrating Adobe Experience Manager (AEM) Forms from version 6.5 to AEM Forms Cloud Service (CS) format.

## Overview

This skill provides a conversational, iterative approach to content migration using:

- **Transformer Agent** - Applies configurable rules to convert XML structures
- **Reviewer Agent** - Compares transformations against gold standards
- **Natural Language Rules** - Human-readable migration rules in Markdown
- **Ambiguity Detection** - Flags items requiring human decision

## Quick Start

### With Claude Code

```bash
# Clone the repository
git clone https://github.com/your-org/aem-forms-migration.git
cd aem-forms-migration

# Start Claude Code
claude

# Transform a form
> Transform source-content.xml using the migration rules
```

### With Claude.ai

1. Upload `SKILL.md` at the start of your session
2. Upload your source XML file
3. Say: "Transform this form"

## Commands

| Command | Description |
|---------|-------------|
| `transform` | Transform a source file |
| `review` | Compare against gold standard |
| `show rules` | Display current rules |
| `add rule` | Add a new rule |
| `apply suggestions` | Apply reviewer's suggestions |
| `resolve ambiguity` | Resolve a flagged item |

See [SKILL.md](SKILL.md) for full command reference.

## Project Structure

```
├── SKILL.md                 # Main skill entry point
├── agents/
│   ├── transformer.md       # Transformation logic
│   └── reviewer.md          # Review/diff logic
├── rules/
│   └── forms-65-to-cs.md    # Migration rules
├── lib/
│   └── transform_engine.py  # Python utilities
├── templates/
│   └── jinja/               # Jinja2 templates
├── examples/
│   ├── source/              # Sample inputs
│   └── gold/                # Expected outputs
└── outputs/                 # Session artifacts (gitignored)
```

## Rule Format

Rules are written in natural language Markdown:

```markdown
## Property Renames
- `css` → `cssClass`
- `bindRef` → `dataRef`
- `mandatory` → `required`

## Conditional Rules
- IF `name` contains "FirstName" THEN use `firstname` component
```

## Workflow

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Transform  │────▶│   Review    │────▶│   Update    │
│             │     │             │     │   Rules     │
└─────────────┘     └─────────────┘     └──────┬──────┘
                                               │
                    ◀──────────────────────────┘
                         (iterate until satisfied)
```

## Team Collaboration

1. Clone this repository
2. Work with Claude to transform forms
3. Review and accept rule improvements
4. Commit updated rules
5. Team members pull latest rules

## Requirements

- Claude AI (claude.ai or Claude Code)
- Python 3.8+ with `lxml` (for Python utilities)
- Source AEM Forms 6.5 content files

## Installation

```bash
# Clone
git clone https://github.com/your-org/aem-forms-migration.git

# Install Python dependencies (optional, for direct script usage)
pip install lxml jinja2
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add/modify rules in `rules/forms-65-to-cs.md`
4. Test with sample forms
5. Submit a pull request

## License

MIT License - See [LICENSE](LICENSE) for details.

## Support

- [Open an issue](https://github.com/your-org/aem-forms-migration/issues)
- Review the [SKILL.md](SKILL.md) documentation
