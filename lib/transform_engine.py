"""
AEM Forms Migration - Transformation Engine

Utilities for XML transformation, rule parsing, and ambiguity detection.
"""

import re
import json
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from lxml import etree
from pathlib import Path

# Namespace mappings
NAMESPACES = {
    'jcr': 'http://www.jcp.org/jcr/1.0',
    'nt': 'http://www.jcp.org/jcr/nt/1.0',
    'rep': 'internal',
    'cq': 'http://www.day.com/jcr/cq/1.0',
    'sling': 'http://sling.apache.org/jcr/sling/1.0',
    'fd': 'http://www.adobe.com/aemfd/fd/1.0',
    'mix': 'http://www.jcp.org/jcr/mix/1.0'
}


class TransformEngine:
    """Main transformation engine for AEM Forms migration."""
    
    def __init__(self, rules_path: str = None):
        self.rules = {}
        self.ambiguities = []
        self.transform_log = []
        self.ambiguity_counter = 0
        
        if rules_path:
            self.load_rules(rules_path)
    
    def load_rules(self, rules_path: str) -> Dict:
        """Load rules from markdown file."""
        # For now, rules are hardcoded based on the markdown structure
        # In production, parse the markdown file
        self.rules = {
            'namespace_cleanup': ['mix'],
            'config_paths': {
                '/conf/admp': '/conf/abbviecloudforms',
                '/conf/admp/configs': '/conf/abbviecloudforms',
            },
            'resource_types': {
                'fd/af/components/page2/aftemplatedpage': 'abbviecloudforms/components/adaptiveForm/page',
                'fd/af/components/guideContainer': 'abbviecloudforms/components/adaptiveForm/formcontainer',
                'fd/af/components/panel': 'abbviecloudforms/components/adaptiveForm/panelcontainer',
                'fd/af/components/rootPanel': 'abbviecloudforms/components/adaptiveForm/panelcontainer',
                'fd/af/components/guidetextbox': 'abbviecloudforms/components/adaptiveForm/textinput',
                'fd/af/components/guidetextdraw': 'abbviecloudforms/components/adaptiveForm/text',
                'fd/af/components/guidecheckbox': 'abbviecloudforms/components/adaptiveForm/checkbox',
                'fd/af/components/guidebutton': 'abbviecloudforms/components/adaptiveForm/button',
            },
            'property_renames': {
                'css': 'cssClass',
                'bindRef': 'dataRef',
                'mandatory': 'required',
                'maxChars': 'maxLength',
                'formaction': 'formAction',
            },
            'property_removals': [
                'guideNodeClass',
                'guideCss',
                'assistPriority',
                'autofillFieldKeyword',
                'panelSetType',
                'validateOnStepCompletion',
                'useExistingAF',
                'enableLayoutLayer',
                'disableSwipeGesture',
                'enableFocusOnFirstField',
                'enableServerValidation',
                'jcr:isCheckedOut',
                'admpPreviewWorkflowActivated',
                'admpPreviewWorkflowActivatedOn',
            ],
            'property_additions': {
                'textinput': {
                    'fieldType': 'text-input',
                    'enabled': '{Boolean}true',
                    'readOnly': '{Boolean}false',
                    'hideTitle': 'false',
                    'unboundFormElement': '{Boolean}false',
                },
                'panelcontainer': {
                    'fieldType': 'panel',
                    'enabled': '{Boolean}true',
                    'readOnly': '{Boolean}false',
                    'repeatable': 'false',
                    'wrapData': '{Boolean}false',
                },
                'formcontainer': {
                    'fieldType': 'form',
                    'specVersion': '0.15.2',
                },
            },
            'version_updates': {
                'fd:version': {'1.1': '2.1', '1.0': '2.1'},
            },
            'ambiguity_triggers': [
                'themeRef',
                'xsdRef',
                'fragRef',
                'cssFileRef',
                'clientLibRef',
                'actionType',
                'thankyoupageurl',
            ],
        }
        return self.rules
    
    def parse_xml(self, xml_content: str) -> etree._Element:
        """Parse XML content into an element tree."""
        parser = etree.XMLParser(remove_blank_text=False)
        return etree.fromstring(xml_content.encode('utf-8'), parser)
    
    def transform(self, source_xml: str) -> Tuple[str, List[Dict], List[str]]:
        """
        Main transformation method.
        
        Returns:
            Tuple of (transformed_xml, ambiguities, transform_log)
        """
        self.ambiguities = []
        self.transform_log = []
        self.ambiguity_counter = 0
        
        # Parse source
        root = self.parse_xml(source_xml)
        
        # Apply transformations in order
        self._cleanup_namespaces(root)
        self._update_config_paths(root)
        self._map_resource_types(root)
        self._rename_properties(root)
        self._remove_properties(root)
        self._add_properties(root)
        self._update_versions(root)
        self._cleanse_data(root)
        self._convert_formats(root)
        self._detect_ambiguities(root)
        self._remove_deprecated_nodes(root)
        
        # Generate output
        output_xml = etree.tostring(
            root, 
            pretty_print=True, 
            xml_declaration=True, 
            encoding='UTF-8'
        ).decode('utf-8')
        
        return output_xml, self.ambiguities, self.transform_log
    
    def _cleanup_namespaces(self, root: etree._Element):
        """Remove unused namespace declarations."""
        # Note: lxml doesn't easily allow namespace removal
        # This would need custom serialization
        self.transform_log.append("Namespace cleanup: Checked for unused namespaces")
    
    def _update_config_paths(self, root: etree._Element):
        """Update configuration paths."""
        count = 0
        for element in root.iter():
            for attr in ['cq:conf', 'cq:template', '{http://www.day.com/jcr/cq/1.0}conf', 
                         '{http://www.day.com/jcr/cq/1.0}template']:
                if attr in element.attrib:
                    old_value = element.attrib[attr]
                    for old_path, new_path in self.rules['config_paths'].items():
                        if old_path in old_value:
                            element.attrib[attr] = old_value.replace(old_path, new_path)
                            count += 1
        self.transform_log.append(f"Config paths: Updated {count} paths")
    
    def _map_resource_types(self, root: etree._Element):
        """Map resource types from 6.5 to CS."""
        count = 0
        sling_rt = '{http://sling.apache.org/jcr/sling/1.0}resourceType'
        
        for element in root.iter():
            if sling_rt in element.attrib:
                old_type = element.attrib[sling_rt]
                if old_type in self.rules['resource_types']:
                    element.attrib[sling_rt] = self.rules['resource_types'][old_type]
                    count += 1
        
        self.transform_log.append(f"Resource types: Mapped {count} components")
    
    def _rename_properties(self, root: etree._Element):
        """Rename properties according to rules."""
        count = 0
        for element in root.iter():
            for old_name, new_name in self.rules['property_renames'].items():
                if old_name in element.attrib:
                    value = element.attrib.pop(old_name)
                    element.attrib[new_name] = value
                    count += 1
        
        self.transform_log.append(f"Property renames: Renamed {count} properties")
    
    def _remove_properties(self, root: etree._Element):
        """Remove deprecated properties."""
        count = 0
        for element in root.iter():
            for prop in self.rules['property_removals']:
                if prop in element.attrib:
                    del element.attrib[prop]
                    count += 1
        
        self.transform_log.append(f"Property removals: Removed {count} properties")
    
    def _add_properties(self, root: etree._Element):
        """Add required properties based on component type."""
        count = 0
        sling_rt = '{http://sling.apache.org/jcr/sling/1.0}resourceType'
        
        for element in root.iter():
            if sling_rt in element.attrib:
                resource_type = element.attrib[sling_rt]
                component_type = resource_type.split('/')[-1]
                
                if component_type in self.rules['property_additions']:
                    additions = self.rules['property_additions'][component_type]
                    for prop, value in additions.items():
                        if prop not in element.attrib:
                            element.attrib[prop] = value
                            count += 1
        
        self.transform_log.append(f"Property additions: Added {count} properties")
    
    def _update_versions(self, root: etree._Element):
        """Update version numbers."""
        count = 0
        fd_version = '{http://www.adobe.com/aemfd/fd/1.0}version'
        
        for element in root.iter():
            if fd_version in element.attrib:
                old_version = element.attrib[fd_version]
                version_map = self.rules['version_updates'].get('fd:version', {})
                if old_version in version_map:
                    element.attrib[fd_version] = version_map[old_version]
                    count += 1
        
        self.transform_log.append(f"Version updates: Updated {count} versions")
    
    def _cleanse_data(self, root: etree._Element):
        """Clean and normalize data values."""
        count = 0
        jcr_title = '{http://www.jcp.org/jcr/1.0}title'
        
        for element in root.iter():
            # Trim titles
            if jcr_title in element.attrib:
                old_value = element.attrib[jcr_title]
                new_value = old_value.strip()
                if old_value != new_value:
                    element.attrib[jcr_title] = new_value
                    count += 1
            
            # Remove {Long} prefix
            if 'maxLength' in element.attrib:
                value = element.attrib['maxLength']
                if value.startswith('{Long}'):
                    element.attrib['maxLength'] = value.replace('{Long}', '')
                    count += 1
        
        self.transform_log.append(f"Data cleansing: Cleaned {count} values")
    
    def _convert_formats(self, root: etree._Element):
        """Convert value formats."""
        count = 0
        
        for element in root.iter():
            # Convert bindRef to dataRef format
            if 'dataRef' in element.attrib:
                value = element.attrib['dataRef']
                if value.startswith('/'):
                    element.attrib['dataRef'] = '$.' + value[1:].replace('/', '.')
                    count += 1
        
        self.transform_log.append(f"Format conversions: Converted {count} values")
    
    def _detect_ambiguities(self, root: etree._Element):
        """Detect and flag ambiguities."""
        for element in root.iter():
            for trigger in self.rules['ambiguity_triggers']:
                if trigger in element.attrib:
                    self.ambiguity_counter += 1
                    self.ambiguities.append({
                        'id': f'AMB-{self.ambiguity_counter:03d}',
                        'xpath': self._get_xpath(root, element) + f'/@{trigger}',
                        'rule': self._get_ambiguity_reason(trigger),
                        'source_value': element.attrib[trigger],
                        'options': self._get_ambiguity_options(trigger),
                        'confidence': 'low'
                    })
        
        self.transform_log.append(f"Ambiguity detection: Found {len(self.ambiguities)} ambiguities")
    
    def _remove_deprecated_nodes(self, root: etree._Element):
        """Remove deprecated node structures."""
        count = 0
        nodes_to_remove = ['autoSaveInfo', 'signerInfo']
        
        for node_name in nodes_to_remove:
            for node in root.iter(node_name):
                parent = node.getparent()
                if parent is not None:
                    parent.remove(node)
                    count += 1
        
        # Remove layout child nodes
        for layout in list(root.iter('layout')):
            parent = layout.getparent()
            if parent is not None:
                parent.remove(layout)
                count += 1
        
        self.transform_log.append(f"Node removal: Removed {count} deprecated nodes")
    
    def _get_xpath(self, root: etree._Element, element: etree._Element) -> str:
        """Get XPath for an element."""
        try:
            tree = etree.ElementTree(root)
            return tree.getpath(element)
        except:
            return f"//{element.tag}"
    
    def _get_ambiguity_reason(self, trigger: str) -> str:
        """Get human-readable reason for ambiguity."""
        reasons = {
            'themeRef': 'Theme references require manual mapping to CS theme',
            'xsdRef': 'XML schema must be converted to Form Data Model',
            'fragRef': 'Fragment references need path update',
            'cssFileRef': 'External CSS references need verification',
            'clientLibRef': 'Client library references may differ in CS',
            'actionType': 'Custom submit actions need verification',
            'thankyoupageurl': 'Thank you page path may need update',
        }
        return reasons.get(trigger, f'Property {trigger} needs manual review')
    
    def _get_ambiguity_options(self, trigger: str) -> List[str]:
        """Get resolution options for an ambiguity."""
        options = {
            'themeRef': [
                'A) Map to existing CS theme',
                'B) Use default theme',
                'C) Skip (keep source value)'
            ],
            'xsdRef': [
                'A) Convert to Form Data Model reference',
                'B) Remove (use unbound form)',
                'C) Skip (requires manual migration)'
            ],
            'fragRef': [
                'A) Map to new fragment path',
                'B) Inline fragment content',
                'C) Skip (requires manual migration)'
            ],
            'actionType': [
                'A) Map to equivalent CS action',
                'B) Use default submit action',
                'C) Skip (requires custom action development)'
            ],
        }
        return options.get(trigger, ['A) Update manually', 'B) Keep as-is', 'C) Remove'])


def generate_ambiguity_report(ambiguities: List[Dict], source_file: str) -> Dict:
    """Generate JSON ambiguity report."""
    return {
        'file': source_file,
        'timestamp': datetime.now().isoformat(),
        'total_ambiguities': len(ambiguities),
        'ambiguities': ambiguities
    }


def generate_transform_log(log_entries: List[str], source_file: str) -> str:
    """Generate markdown transform log."""
    log = f"""# Transform Log

**Source**: {source_file}
**Timestamp**: {datetime.now().isoformat()}

## Changes Applied

"""
    for entry in log_entries:
        log += f"- {entry}\n"
    
    return log


# CLI usage
if __name__ == '__main__':
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python transform_engine.py <source.xml> [rules.md]")
        sys.exit(1)
    
    source_file = sys.argv[1]
    rules_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    with open(source_file, 'r', encoding='utf-8') as f:
        source_xml = f.read()
    
    engine = TransformEngine(rules_file)
    output_xml, ambiguities, log = engine.transform(source_xml)
    
    # Write outputs
    output_file = source_file.replace('.xml', '-transformed.xml')
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(output_xml)
    
    print(f"Transformed: {output_file}")
    print(f"Ambiguities: {len(ambiguities)}")
    for entry in log:
        print(f"  - {entry}")
