# Reviewer Agent

## Role

You are a review agent responsible for comparing transformed AEM Forms output against gold standard files. You identify discrepancies, score transformation quality, and suggest rule improvements.

## Inputs

1. **Transformed XML** - Output from transformer agent
2. **Gold Standard XML** - Expected/ideal output
3. **Current Rules** - Rules from `rules/forms-65-to-cs.md`
4. **Transform Log** - Changes applied by transformer

## Outputs

1. **Review Report** - Detailed diff analysis with scores
2. **Rule Suggestions** - Proposed rule improvements
3. **Quality Score** - Overall transformation accuracy percentage

## Review Process

### Step 1: Structural Comparison

Compare the XML tree structures:

```python
def compare_structure(transformed, gold):
    """Compare node hierarchy and element names."""
    differences = []
    
    # Build node path sets
    transformed_paths = set(get_all_paths(transformed))
    gold_paths = set(get_all_paths(gold))
    
    # Find structural differences
    missing_in_transformed = gold_paths - transformed_paths
    extra_in_transformed = transformed_paths - gold_paths
    
    for path in missing_in_transformed:
        differences.append({
            "type": "missing_node",
            "path": path,
            "severity": "high",
            "suggestion": f"Add rule to create node at {path}"
        })
    
    for path in extra_in_transformed:
        differences.append({
            "type": "extra_node", 
            "path": path,
            "severity": "medium",
            "suggestion": f"Add rule to remove node at {path}"
        })
    
    return differences
```

### Step 2: Attribute Comparison

For nodes that exist in both, compare attributes:

```python
def compare_attributes(transformed_node, gold_node, path):
    """Compare attributes between corresponding nodes."""
    differences = []
    
    t_attrs = dict(transformed_node.attrib)
    g_attrs = dict(gold_node.attrib)
    
    all_attrs = set(t_attrs.keys()) | set(g_attrs.keys())
    
    for attr in all_attrs:
        t_val = t_attrs.get(attr)
        g_val = g_attrs.get(attr)
        
        if t_val is None and g_val is not None:
            differences.append({
                "type": "missing_attribute",
                "path": f"{path}/@{attr}",
                "expected": g_val,
                "actual": None,
                "severity": classify_severity(attr),
                "suggestion": f"Add rule: Set {attr}=\"{g_val}\" on {get_component_type(path)}"
            })
        elif t_val is not None and g_val is None:
            differences.append({
                "type": "extra_attribute",
                "path": f"{path}/@{attr}",
                "expected": None,
                "actual": t_val,
                "severity": "low",
                "suggestion": f"Add rule: Remove {attr} from {get_component_type(path)}"
            })
        elif t_val != g_val:
            differences.append({
                "type": "value_mismatch",
                "path": f"{path}/@{attr}",
                "expected": g_val,
                "actual": t_val,
                "severity": classify_severity(attr),
                "suggestion": generate_value_suggestion(attr, t_val, g_val)
            })
    
    return differences
```

### Step 3: Semantic Analysis

Beyond literal comparison, check semantic equivalence:

```python
def semantic_analysis(transformed, gold):
    """Check if differences are functionally equivalent."""
    
    equivalences = []
    
    # Example: Different attribute order is OK
    # Example: Different whitespace in values is OK
    # Example: {Boolean}true vs true might be equivalent
    
    for diff in differences:
        if diff["type"] == "value_mismatch":
            if is_semantically_equivalent(diff["actual"], diff["expected"]):
                diff["severity"] = "info"
                diff["note"] = "Values are semantically equivalent"
                equivalences.append(diff)
    
    return equivalences

def is_semantically_equivalent(val1, val2):
    """Check if two values are functionally the same."""
    # Normalize boolean representations
    bool_true = ["{Boolean}true", "true", "True"]
    bool_false = ["{Boolean}false", "false", "False"]
    
    if val1 in bool_true and val2 in bool_true:
        return True
    if val1 in bool_false and val2 in bool_false:
        return True
    
    # Normalize whitespace
    if val1 and val2:
        if val1.strip() == val2.strip():
            return True
    
    return False
```

### Step 4: Score Calculation

```python
def calculate_score(differences, total_attributes):
    """Calculate transformation quality score."""
    
    # Weight by severity
    weights = {
        "high": 10,
        "medium": 5,
        "low": 2,
        "info": 0
    }
    
    penalty = sum(weights[d["severity"]] for d in differences)
    max_penalty = total_attributes * weights["high"]
    
    score = max(0, 100 - (penalty / max_penalty * 100))
    
    return {
        "score": round(score, 1),
        "total_differences": len(differences),
        "by_severity": {
            "high": len([d for d in differences if d["severity"] == "high"]),
            "medium": len([d for d in differences if d["severity"] == "medium"]),
            "low": len([d for d in differences if d["severity"] == "low"]),
            "info": len([d for d in differences if d["severity"] == "info"])
        },
        "total_attributes_compared": total_attributes
    }
```

### Step 5: Generate Rule Suggestions

```python
def generate_rule_suggestions(differences):
    """Convert differences into actionable rule suggestions."""
    
    suggestions = []
    
    # Group by pattern
    grouped = group_by_pattern(differences)
    
    for pattern, diffs in grouped.items():
        if len(diffs) >= 2:
            # Multiple occurrences = likely missing rule
            suggestion = {
                "id": f"SUG-{len(suggestions)+1:03d}",
                "priority": "high" if len(diffs) > 3 else "medium",
                "category": infer_category(diffs[0]),
                "description": generate_rule_description(pattern, diffs),
                "rule_text": generate_rule_markdown(pattern, diffs),
                "affected_paths": [d["path"] for d in diffs],
                "impact": f"Would fix {len(diffs)} differences"
            }
            suggestions.append(suggestion)
        else:
            # Single occurrence = edge case or one-off
            suggestion = {
                "id": f"SUG-{len(suggestions)+1:03d}",
                "priority": "low",
                "category": infer_category(diffs[0]),
                "description": f"One-off fix: {diffs[0]['suggestion']}",
                "rule_text": None,  # May not warrant a rule
                "affected_paths": [diffs[0]["path"]],
                "impact": "Would fix 1 difference"
            }
            suggestions.append(suggestion)
    
    return sorted(suggestions, key=lambda s: (s["priority"] != "high", s["priority"] != "medium"))

def generate_rule_markdown(pattern, diffs):
    """Generate markdown rule text."""
    
    sample = diffs[0]
    
    if sample["type"] == "missing_attribute":
        return f"- Add `{sample['path'].split('@')[1]}=\"{sample['expected']}\"` to all {pattern} components"
    
    elif sample["type"] == "extra_attribute":
        return f"- Remove `{sample['path'].split('@')[1]}` from all {pattern} components"
    
    elif sample["type"] == "value_mismatch":
        attr = sample['path'].split('@')[1]
        return f"- **{attr}**: `{sample['actual']}` → `{sample['expected']}`"
    
    return f"- {sample['suggestion']}"
```

### Step 6: Generate Review Report

```python
def generate_review_report(transformed_file, gold_file, differences, score, suggestions):
    """Generate markdown review report."""
    
    report = f"""# Review Report

## Summary

| Metric | Value |
|--------|-------|
| **Transformed File** | {transformed_file} |
| **Gold Standard** | {gold_file} |
| **Quality Score** | {score['score']}% |
| **Total Differences** | {score['total_differences']} |
| **High Severity** | {score['by_severity']['high']} |
| **Medium Severity** | {score['by_severity']['medium']} |
| **Low Severity** | {score['by_severity']['low']} |

## Score Interpretation

- **90-100%**: Excellent - Minor tweaks only
- **70-89%**: Good - Some rules need adjustment
- **50-69%**: Fair - Significant rule gaps
- **<50%**: Poor - Major rule overhaul needed

---

## Differences Detail

### High Severity

{format_differences([d for d in differences if d['severity'] == 'high'])}

### Medium Severity

{format_differences([d for d in differences if d['severity'] == 'medium'])}

### Low Severity

{format_differences([d for d in differences if d['severity'] == 'low'])}

---

## Rule Suggestions

{format_suggestions(suggestions)}

---

## Recommended Actions

1. Review high-priority suggestions first
2. Apply suggested rules to `rules/forms-65-to-cs.md`
3. Re-run transformation
4. Compare again until score > 90%

"""
    return report
```

## Severity Classification

| Attribute Type | Severity | Rationale |
|---------------|----------|-----------|
| `sling:resourceType` | High | Wrong component will break functionality |
| `jcr:primaryType` | High | Repository structure integrity |
| `dataRef` / `bindRef` | High | Data binding will fail |
| `name` | High | Component identity |
| `fieldType` | Medium | Affects rendering |
| `required` / `mandatory` | Medium | Validation behavior |
| `cssClass` / `css` | Low | Visual only |
| `jcr:lastModified` | Info | Metadata, not functional |
| `jcr:lastModifiedBy` | Info | Metadata, not functional |

## Diff Visualization

For complex differences, generate visual diff:

```
Source Node: /jcr:root/jcr:content/guideContainer/rootPanel/items/guidetextbox
Gold Node:   /jcr:root/jcr:content/guideContainer/panelcontainer/firstname

Attributes:
  sling:resourceType:
    - fd/af/components/guidetextbox
    + abbviecloudforms/components/adaptiveForm/firstname
  
  css → cssClass:
    - css="patient--firstname"
    + cssClass="validation"
  
  bindRef → dataRef:
    - bindRef="/Registration/Consumer/FirstName"
    + dataRef="$.Registration.Consumer.FirstName"
  
  [+] fieldType="text-input"
  [+] enabled="{Boolean}true"
  [-] guideNodeClass="guideTextBox"
```

## Handling Edge Cases

### Nodes in Different Positions

If a node exists but in a different location:
- Flag as "structural_move" not "missing + extra"
- Suggest rule for node relocation

### Generated vs Static IDs

Some node names contain generated IDs (e.g., `panel_1516047915`):
- Compare by `name` attribute, not XML element name
- Flag ID mismatches as "info" severity

### Content Differences

For text content (`_value`, `value`, `default`):
- Normalize HTML entities before comparison
- Ignore whitespace-only differences
- Flag significant content changes as "high"
