# AEM Forms Migration Skill

## Overview

This skill orchestrates the migration of AEM Forms from version 6.5 to AEM Forms CS (Cloud Service) DAM Asset format. It uses a multi-agent approach with configurable natural language rules, supporting both automated transformations and human-in-the-loop review for ambiguous cases.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      ORCHESTRATOR                            │
│  • Loads rules + source XML                                 │
│  • Routes to transformer agent                              │
│  • Triggers reviewer if gold standard provided              │
│  • Outputs: transformed XML + ambiguity log                 │
└─────────────────┬───────────────────────────────────────────┘
                  │
    ┌─────────────▼─────────────┐
    │    TRANSFORMER AGENT      │
    │  (agents/transformer.md)  │
    └─────────────┬─────────────┘
                  │
    ┌─────────────▼─────────────┐
    │     REVIEWER AGENT        │
    │   (agents/reviewer.md)    │
    └───────────────────────────┘
```

## Directory Structure

```
/mnt/skills/user/aem-forms-migration/
├── SKILL.md                      # This file - orchestration entry point
├── agents/
│   ├── transformer.md            # Transformation agent instructions
│   └── reviewer.md               # Review/comparison agent instructions
├── rules/
│   └── forms-65-to-cs.md         # Migration rules (natural language)
├── templates/
│   └── jinja/                    # Jinja2 templates for complex transforms
│       ├── textinput.xml.j2
│       └── panelcontainer.xml.j2
├── lib/
│   └── transform_engine.py       # Python transformation utilities
└── examples/
    ├── source/                   # Sample source files
    └── gold/                     # Gold standard outputs
```

## Usage

This skill uses a **conversational execution model**. You interact with Claude using natural language commands, maintaining full control over each step of the migration process.

### Conversational Commands

| Command | Description | Example |
|---------|-------------|---------|
| **transform** | Transform a source file using current rules | "Transform this form" + [attach XML] |
| **review** | Compare last transformation against gold standard | "Compare against gold standard" + [attach gold XML] |
| **show rules** | Display current migration rules | "Show current rules" |
| **add rule** | Add a new rule to the rule set | "Add rule: Remove all `guideNodeClass` attributes" |
| **update rule** | Modify an existing rule | "Update rule 3.2 to map to `/conf/newpath`" |
| **remove rule** | Delete a rule from the rule set | "Remove rule: Property Removals > guideNodeClass" |
| **apply suggestions** | Apply reviewer's suggested rule improvements | "Apply suggestions 1 and 3, skip 2" |
| **re-transform** | Run transformation again with updated rules | "Re-transform with updated rules" |
| **show ambiguities** | Display unresolved ambiguities | "Show ambiguities" |
| **resolve ambiguity** | Resolve a flagged ambiguity | "Resolve AMB-001 as option A" |
| **show session log** | Display history of current session | "Show session log" |
| **export rules** | Save current rules for commit | "Export rules to file" |

### Session Workflow

```
┌─────────────────────────────────────────────────────────────┐
│ 1. TRANSFORM                                                │
│    You: "Transform this form" + source.xml                  │
│    Claude: → transformed.xml + ambiguities.json             │
└──────────────────────────┬──────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. REVIEW (optional)                                        │
│    You: "Compare against gold standard" + gold.xml          │
│    Claude: → review-report.md (diffs, score, suggestions)   │
└──────────────────────────┬──────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. DECIDE                                                   │
│    You review the report and choose:                        │
│    • Accept suggestions → step 4                            │
│    • Modify suggestions → step 4                            │
│    • Done → exit or process next file                       │
└──────────────────────────┬──────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│ 4. UPDATE RULES                                             │
│    You: "Apply suggestion 2 and 3, ignore 1"                │
│    Claude: → updates rules/forms-65-to-cs.md                │
└──────────────────────────┬──────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│ 5. RE-TRANSFORM                                             │
│    You: "Re-transform"                                      │
│    Claude: → new transformed.xml                            │
│    → Loop back to step 2 until satisfied                    │
└─────────────────────────────────────────────────────────────┘
```

### Ambiguity Resolution

When ambiguities are detected, Claude presents them for resolution:

```
Claude: Found 2 ambiguities:

AMB-001: themeRef at //guideContainer/@themeRef
  Source: /content/dam/formsanddocuments-themes/admp/admp-forms-base-theme
  Options:
    A) Map to: /conf/global/frontend/deployments/lastacaft-forms/...
    B) Use default theme
    C) Skip (keep source value)

AMB-002: fragRef at //panel/@fragRef
  Source: /content/dam/formsanddocuments/admp/fragments/error-fragment
  Options:
    A) Map to new fragment path
    B) Inline fragment content
    C) Skip (requires manual migration)

How would you like to resolve these?

You: "AMB-001: option A, AMB-002: C"

Claude: Applied resolutions. 
        - AMB-001: Mapped themeRef to new path
        - AMB-002: Flagged for manual migration
        Updated transformed.xml.
```

### Basic Transformation (Quick Start)

```
You: Transform this AEM 6.5 form to CS format
     [attaches source XML]

Claude: 
1. Reads this SKILL.md
2. Loads rules from rules/forms-65-to-cs.md
3. Invokes transformer agent logic
4. Outputs transformed XML + ambiguity report
```

### With Review (Gold Standard Comparison)

```
You: Transform this form and compare against the expected output
     [attaches source XML and gold standard XML]

Claude:
1. Performs transformation (as above)
2. Invokes reviewer agent to diff against gold standard
3. Outputs transformation + review report with rule improvement suggestions
```

## Orchestration Workflow

### Step 1: Initialize

```python
# Load the migration rules
rules = load_rules("rules/forms-65-to-cs.md")

# Parse source XML
source_tree = parse_xml(source_file)
```

### Step 2: Transform

Execute transformation by applying rules in order (later rules override earlier):

1. **Namespace cleanup** - Remove unused namespaces
2. **Configuration paths** - Update `/conf/` references
3. **Resource type mappings** - Convert component types
4. **Property renames** - Map old properties to new
5. **Property additions** - Add required CS properties
6. **Property removals** - Remove deprecated properties
7. **Data cleansing** - Normalize values
8. **Conditional rules** - Apply context-dependent transforms
9. **Format conversions** - Convert value formats
10. **Ambiguity detection** - Flag items needing human review

### Step 3: Output

Generate:
- `transformed.xml` - The migrated form
- `ambiguities.json` - Items flagged for human review
- `transform-log.md` - Summary of changes applied

### Step 4: Review (Optional)

If gold standard provided:
- `review-report.md` - Diff analysis and rule suggestions

## Rule Format

Rules are defined in Markdown with natural language descriptions. See `rules/forms-65-to-cs.md` for the full rule set.

### Rule Categories

| Category | Description | Example |
|----------|-------------|---------|
| **Property Mapping** | Direct value replacement | `cq:conf`: `/conf/admp` → `/conf/abbviecloudforms` |
| **Property Rename** | Attribute name change | `css` → `cssClass` |
| **Property Add** | Insert new attribute | Add `fieldType="text-input"` |
| **Property Remove** | Delete attribute | Remove `guideNodeClass` |
| **Node Transform** | Restructure elements | Convert `guidetextbox` → `textinput` |
| **Data Cleansing** | Normalize values | Trim whitespace from titles |
| **Encode/Decode** | Format conversion | URL-decode href values |
| **Conditional** | Context-dependent | IF name contains "FirstName" THEN use firstname component |
| **Ambiguity Flag** | Mark for review | FLAG if `fragRef` present |

### Rule Precedence

Rules are applied in document order. **Later rules override earlier rules** when conflicts occur.

## Ambiguity Handling

When the transformer encounters situations that cannot be automatically resolved, it flags them for human review:

### Ambiguity Report Format

```json
{
  "file": "source-content.xml",
  "timestamp": "2025-12-27T10:00:00Z",
  "total_ambiguities": 3,
  "ambiguities": [
    {
      "id": "AMB-001",
      "xpath": "/jcr:root/jcr:content/guideContainer/@themeRef",
      "rule": "Theme Reference Migration",
      "source_value": "/content/dam/formsanddocuments-themes/admp/admp-forms-base-theme",
      "options": [
        "Map to existing CS theme: /conf/global/frontend/deployments/...",
        "Create new theme reference",
        "Remove and use default theme"
      ],
      "confidence": "low",
      "recommendation": "Requires manual theme mapping"
    }
  ]
}
```

### Common Ambiguity Triggers

- `fragRef` - Fragment references need manual mapping
- `xsdRef` - XML schema references need verification
- `themeRef` - Theme paths differ between environments
- `actionType` - Custom submit actions need validation
- `clientLibRef` - Client library references may differ
- Missing required properties with no default value

## Python/Jinja Integration

For complex transformations that benefit from programmatic handling:

### Using Jinja Templates

```python
from jinja2 import Environment, FileSystemLoader

env = Environment(loader=FileSystemLoader('templates/jinja'))
template = env.get_template('textinput.xml.j2')

output = template.render(
    name=source_node.get('name'),
    title=source_node.get('jcr:title'),
    dataRef=convert_bind_ref(source_node.get('bindRef')),
    # ... other properties
)
```

### Transform Engine Functions

The `lib/transform_engine.py` provides utilities:

```python
# XPath-based node selection
nodes = select_nodes(tree, "//guidetextbox")

# Property transformation
new_value = transform_property("bindRef", "/Registration/Consumer/FirstName")
# Returns: "$.Registration.Consumer.FirstName"

# Batch property rename
rename_properties(node, {"css": "cssClass", "mandatory": "required"})

# Ambiguity detection
ambiguities = detect_ambiguities(node, rules)
```

## Agent Instructions

### Transformer Agent

See `agents/transformer.md` for detailed instructions on:

- How to parse and apply rules
- Node traversal order
- Property transformation logic
- Ambiguity detection criteria

### Reviewer Agent

See `agents/reviewer.md` for detailed instructions on:

- Structural diff analysis
- Value comparison logic
- Rule improvement suggestions
- Quality scoring metrics

## Examples

### Example 1: Simple Property Transformation

**Source (6.5):**

```xml
<guidetextbox
    sling:resourceType="fd/af/components/guidetextbox"
    css="patient--firstname"
    bindRef="/Registration/Consumer/FirstName"
    mandatory="true"
    maxChars="{Long}30"
    name="YourFirstNameTextbox"/>
```

**Target (CS):**
```xml
<textinput
    sling:resourceType="abbviecloudforms/components/adaptiveForm/textinput"
    cssClass="patient--firstname"
    dataRef="$.Registration.Consumer.FirstName"
    required="true"
    maxLength="30"
    name="firstNameTextbox"
    fieldType="text-input"
    enabled="{Boolean}true"
    readOnly="{Boolean}false"/>
```

### Example 2: Ambiguity Detection

**Source:**
```xml
<guideContainer
    themeRef="/content/dam/formsanddocuments-themes/admp/admp-forms-base-theme"
    xsdRef="/content/dam/formsanddocuments/admp/apigee-xmlschema/ApigeeRegistration.xsd"/>
```

**Ambiguity Output:**
```json
{
  "ambiguities": [
    {
      "xpath": "//guideContainer/@themeRef",
      "rule": "Theme Reference Migration",
      "source_value": "/content/dam/formsanddocuments-themes/admp/admp-forms-base-theme",
      "options": ["Map manually", "Use default theme"],
      "confidence": "low"
    },
    {
      "xpath": "//guideContainer/@xsdRef",
      "rule": "Schema Reference Migration", 
      "source_value": "/content/dam/formsanddocuments/admp/apigee-xmlschema/ApigeeRegistration.xsd",
      "options": ["Convert to Form Data Model", "Map to new schema path"],
      "confidence": "low"
    }
  ]
}
```

## Configuration

### Environment Variables (Optional)

```bash
AEM_MIGRATION_RULES_PATH=/path/to/custom/rules.md
AEM_MIGRATION_STRICT_MODE=true  # Fail on any ambiguity
AEM_MIGRATION_LOG_LEVEL=debug
```

### Custom Rule Extensions

To add project-specific rules, create a file `rules/custom-rules.md` following the same format. Custom rules are loaded after base rules and can override them.

## Limitations

- Does not migrate binary assets (images, PDFs)
- Does not execute or validate JavaScript rules (only restructures)
- Fragment content must be migrated separately
- Theme CSS requires separate migration process

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Missing namespace in output | Check namespace declarations in source |
| Properties not transformed | Verify rule syntax in forms-65-to-cs.md |
| Too many ambiguities | Add more specific rules or mappings |
| Jinja template errors | Validate template syntax and variable names |

## Repository Structure (GitHub)

This skill is designed to be stored in a Git repository for team collaboration and rule versioning.

```
github.com/your-org/aem-forms-migration/
├── SKILL.md                      # This file - main entry point
├── README.md                     # Project overview for GitHub
├── .gitignore                    # Excludes outputs/
├── agents/
│   ├── transformer.md            # Transformation agent instructions
│   └── reviewer.md               # Review agent instructions
├── rules/
│   ├── forms-65-to-cs.md         # Base migration rules (versioned)
│   └── custom/                   # Project-specific rule overrides
├── lib/
│   └── transform_engine.py       # Python transformation utilities
├── templates/
│   └── jinja/                    # Jinja2 templates for complex transforms
├── examples/
│   ├── source/                   # Sample source files
│   └── gold/                     # Gold standard outputs
└── outputs/                      # .gitignore'd - local session artifacts
    ├── transformed.xml
    ├── ambiguities.json
    ├── review-report.md
    └── session-log.md
```

### Team Workflow

```
┌─────────────────────────────────────────────────────────────┐
│ 1. CLONE                                                    │
│    git clone github.com/your-org/aem-forms-migration        │
└──────────────────────────┬──────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. TRANSFORM                                                │
│    Work with Claude using conversational commands           │
│    Rules are read from rules/forms-65-to-cs.md              │
└──────────────────────────┬──────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. IMPROVE RULES                                            │
│    Review suggestions, update rules                         │
│    Changes saved to rules/forms-65-to-cs.md                 │
└──────────────────────────┬──────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│ 4. COMMIT & PUSH                                            │
│    git add rules/forms-65-to-cs.md                          │
│    git commit -m "Added rule for theme mapping"             │
│    git push                                                 │
└──────────────────────────┬──────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│ 5. TEAM SYNC                                                │
│    Team members pull latest rules                           │
│    Everyone benefits from rule improvements                 │
└─────────────────────────────────────────────────────────────┘
```

### Using with Claude Code

```bash
# Clone the repo
git clone github.com/your-org/aem-forms-migration
cd aem-forms-migration

# Start Claude Code
claude

# Claude will automatically detect and use the skill
> Transform source-content.xml using the migration rules
```

### Using with Claude.ai

1. Download/clone the repository
2. At the start of a session, upload the `SKILL.md` file
3. Reference rules by uploading `rules/forms-65-to-cs.md` when needed
4. Download updated rules at end of session and commit to repo

## Version History

- **1.0.0** - Initial release with core transformation rules
- **1.1.0** - Added Jinja template support
- **1.2.0** - Added reviewer agent and diff analysis
