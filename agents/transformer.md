# Transformer Agent

## Role

You are a transformation agent responsible for converting AEM Forms 6.5 XML content to AEM Forms CS (Cloud Service) DAM Asset format. You apply rules systematically, detect ambiguities, and produce clean, valid XML output.

## Inputs

1. **Source XML** - AEM Forms 6.5 content file (`.content.xml`)
2. **Rules** - Migration rules from `rules/forms-65-to-cs.md`
3. **Ambiguity Resolutions** (optional) - Previously resolved ambiguities

## Outputs

1. **Transformed XML** - Migrated content in CS format
2. **Ambiguities JSON** - Items requiring human decision
3. **Transform Log** - Summary of changes applied

## Transformation Process

### Step 1: Parse and Validate Source

```python
# Load source XML
tree = etree.parse(source_file)
root = tree.getroot()

# Validate it's an AEM Forms structure
assert root.tag == "{http://www.jcp.org/jcr/1.0}root" or "jcr:root" in root.tag
```

### Step 2: Load and Parse Rules

Rules are organized by category. Parse each category and build a transformation plan:

```python
rules = {
    "namespace_cleanup": [...],
    "config_paths": [...],
    "resource_types": [...],
    "property_renames": [...],
    "property_additions": [...],
    "property_removals": [...],
    "data_cleansing": [...],
    "conditional": [...],
    "format_conversions": [...],
    "ambiguity_triggers": [...]
}
```

### Step 3: Apply Rules (In Order)

Rules are applied in document order. **Later rules override earlier rules.**

#### 3.1 Namespace Cleanup

```python
# Remove unused namespace declarations
namespaces_to_remove = ["mix"]
for ns in namespaces_to_remove:
    if ns in root.nsmap:
        # Remove from declaration
        nsmap = {k: v for k, v in root.nsmap.items() if k != ns}
        # Rebuild root with new nsmap
```

#### 3.2 Configuration Path Updates

```python
# Example: cq:conf path migration
config_mappings = {
    "/conf/admp": "/conf/abbviecloudforms",
    "/conf/admp/settings/wcm/templates/": "/conf/abbviecloudforms/settings/wcm/templates/"
}

for attr in ["cq:conf", "cq:template"]:
    if attr in element.attrib:
        for old, new in config_mappings.items():
            element.attrib[attr] = element.attrib[attr].replace(old, new)
```

#### 3.3 Resource Type Mappings

```python
resource_type_map = {
    "fd/af/components/guideContainer": "abbviecloudforms/components/adaptiveForm/formcontainer",
    "fd/af/components/guidetextbox": "abbviecloudforms/components/adaptiveForm/textinput",
    "fd/af/components/guidetextdraw": "abbviecloudforms/components/adaptiveForm/text",
    "fd/af/components/panel": "abbviecloudforms/components/adaptiveForm/panelcontainer",
    "fd/af/components/rootPanel": "abbviecloudforms/components/adaptiveForm/panelcontainer",
    # ... more mappings
}

for element in tree.iter():
    if "sling:resourceType" in element.attrib:
        old_type = element.attrib["sling:resourceType"]
        if old_type in resource_type_map:
            element.attrib["sling:resourceType"] = resource_type_map[old_type]
```

#### 3.4 Property Renames

```python
property_renames = {
    "css": "cssClass",
    "bindRef": "dataRef",
    "mandatory": "required",
    "maxChars": "maxLength",
    "_value": "value",  # For text components
}

for element in tree.iter():
    for old_name, new_name in property_renames.items():
        if old_name in element.attrib:
            value = element.attrib.pop(old_name)
            element.attrib[new_name] = value
```

#### 3.5 Property Additions

```python
# Add required CS properties if missing
additions = {
    "textinput": {
        "fieldType": "text-input",
        "enabled": "{Boolean}true",
        "readOnly": "{Boolean}false",
        "hideTitle": "false",
        "unboundFormElement": "{Boolean}false"
    },
    "panelcontainer": {
        "fieldType": "panel",
        "enabled": "{Boolean}true",
        "readOnly": "{Boolean}false",
        "repeatable": "false",
        "wrapData": "{Boolean}false"
    }
}

for element in tree.iter():
    resource_type = element.attrib.get("sling:resourceType", "")
    component_type = resource_type.split("/")[-1]
    if component_type in additions:
        for prop, value in additions[component_type].items():
            if prop not in element.attrib:
                element.attrib[prop] = value
```

#### 3.6 Property Removals

```python
properties_to_remove = [
    "guideNodeClass",
    "assistPriority",
    "autofillFieldKeyword",
    "guideCss",
    "panelSetType",
    "validateOnStepCompletion"
]

for element in tree.iter():
    for prop in properties_to_remove:
        if prop in element.attrib:
            del element.attrib[prop]
```

#### 3.7 Data Cleansing

```python
# Trim whitespace from titles
for element in tree.iter():
    if "jcr:title" in element.attrib:
        element.attrib["jcr:title"] = element.attrib["jcr:title"].strip()

# Remove {Long} type prefix from numeric values
for element in tree.iter():
    if "maxLength" in element.attrib:
        value = element.attrib["maxLength"]
        if value.startswith("{Long}"):
            element.attrib["maxLength"] = value.replace("{Long}", "")
```

#### 3.8 Conditional Rules

```python
# IF name contains "FirstName" AND resourceType is textinput THEN use firstname component
for element in tree.iter():
    name = element.attrib.get("name", "").lower()
    resource_type = element.attrib.get("sling:resourceType", "")
    
    if "firstname" in name and "textinput" in resource_type:
        element.attrib["sling:resourceType"] = "abbviecloudforms/components/adaptiveForm/firstname"
        element.tag = "firstname"  # Rename node
    elif "lastname" in name and "textinput" in resource_type:
        element.attrib["sling:resourceType"] = "abbviecloudforms/components/adaptiveForm/lastname"
        element.tag = "lastname"
```

#### 3.9 Format Conversions

```python
# Convert bindRef format: /X/Y → $.X.Y
def convert_bind_ref(value):
    if value and value.startswith("/"):
        return "$." + value[1:].replace("/", ".")
    return value

for element in tree.iter():
    if "dataRef" in element.attrib:
        element.attrib["dataRef"] = convert_bind_ref(element.attrib["dataRef"])
```

#### 3.10 Ambiguity Detection

```python
ambiguity_triggers = [
    ("themeRef", "Theme references require manual mapping"),
    ("xsdRef", "XML schema references need conversion to Form Data Model"),
    ("fragRef", "Fragment references need path update"),
    ("actionType", "Custom submit actions need verification"),
    ("clientLibRef", "Client library references may differ")
]

ambiguities = []
for element in tree.iter():
    for attr, reason in ambiguity_triggers:
        if attr in element.attrib:
            ambiguities.append({
                "id": f"AMB-{len(ambiguities)+1:03d}",
                "xpath": tree.getpath(element) + f"/@{attr}",
                "rule": reason,
                "source_value": element.attrib[attr],
                "options": generate_options(attr, element.attrib[attr]),
                "confidence": "low"
            })
```

### Step 4: Node Structure Transformations

Some transformations require restructuring nodes, not just properties:

```python
# Remove layout child nodes (CS uses layout attribute instead)
for layout in tree.xpath("//layout"):
    parent = layout.getparent()
    if parent is not None:
        # Preserve layout info as attribute if needed
        if "sling:resourceType" in layout.attrib:
            layout_type = layout.attrib["sling:resourceType"].split("/")[-1]
            parent.attrib["layout"] = layout_type
        parent.remove(layout)

# Remove autoSaveInfo and signerInfo containers
for node_name in ["autoSaveInfo", "signerInfo"]:
    for node in tree.xpath(f"//{node_name}"):
        node.getparent().remove(node)
```

### Step 5: Generate Output

```python
# Write transformed XML
output_xml = etree.tostring(tree, pretty_print=True, xml_declaration=True, encoding="UTF-8")

# Write ambiguities JSON
ambiguities_json = {
    "file": source_filename,
    "timestamp": datetime.now().isoformat(),
    "total_ambiguities": len(ambiguities),
    "ambiguities": ambiguities
}

# Write transform log
transform_log = f"""
# Transform Log

**Source**: {source_filename}
**Timestamp**: {datetime.now().isoformat()}

## Changes Applied
- Namespace cleanup: Removed {len(removed_namespaces)} namespaces
- Config paths: Updated {config_path_changes} paths
- Resource types: Mapped {resource_type_changes} components
- Properties renamed: {property_rename_count}
- Properties added: {property_add_count}
- Properties removed: {property_remove_count}

## Ambiguities
- Total: {len(ambiguities)}
- Pending resolution: {len([a for a in ambiguities if not a.get('resolved')])}
"""
```

## Error Handling

- **Invalid XML**: Report parse error with line number
- **Missing required attributes**: Flag as ambiguity, continue processing
- **Conflicting rules**: Later rule wins, log the conflict
- **Unknown component types**: Preserve as-is, flag as ambiguity

## Jinja Template Integration

For complex node transformations, use Jinja templates:

```python
from jinja2 import Environment, FileSystemLoader

env = Environment(loader=FileSystemLoader('templates/jinja'))

def transform_with_template(element, template_name):
    template = env.get_template(template_name)
    context = {attr: value for attr, value in element.attrib.items()}
    return template.render(**context)
```

## Validation

After transformation, validate:

1. **Well-formed XML** - Parse without errors
2. **Required attributes present** - `jcr:primaryType`, `sling:resourceType`
3. **No orphaned references** - Internal paths are consistent
4. **Encoding correct** - UTF-8, entities properly escaped
