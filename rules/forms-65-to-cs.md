# AEM Forms 6.5 → CS Migration Rules

> **Version**: 1.0.0  
> **Last Updated**: 2025-12-27  
> **Source**: AEM Forms 6.5  
> **Target**: AEM Forms CS (Cloud Service) DAM Asset Format

---

## 1. Namespace Cleanup

- Remove `mix:` namespace declaration from root element
- Keep: `jcr:`, `nt:`, `rep:`, `cq:`, `sling:`, `fd:`

---

## 2. Configuration Paths

### 2.1 Configuration Root
- **cq:conf**: `/conf/admp` → `/conf/abbviecloudforms`
- **cq:conf**: `/conf/admp/configs` → `/conf/abbviecloudforms`

### 2.2 Template Paths
- **cq:template**: `/conf/admp/settings/wcm/templates/*` → `/conf/abbviecloudforms/settings/wcm/templates/*`
- Example: `/conf/admp/settings/wcm/templates/apigee-registration-template` → `/conf/abbviecloudforms/settings/wcm/templates/apigee-baseregistration`

### 2.3 Add New Config Properties
- Add `sling:configRef` based on form path (FLAG as ambiguity - requires manual mapping)

---

## 3. Resource Type Mappings

### 3.1 Page Components
- `fd/af/components/page2/aftemplatedpage` → `abbviecloudforms/components/adaptiveForm/page`

### 3.2 Container Components
- `fd/af/components/guideContainer` → `abbviecloudforms/components/adaptiveForm/formcontainer`

### 3.3 Panel Components
- `fd/af/components/panel` → `abbviecloudforms/components/adaptiveForm/panelcontainer`
- `fd/af/components/rootPanel` → `abbviecloudforms/components/adaptiveForm/panelcontainer`

### 3.4 Field Components
- `fd/af/components/guidetextbox` → `abbviecloudforms/components/adaptiveForm/textinput`
- `fd/af/components/guidetextdraw` → `abbviecloudforms/components/adaptiveForm/text`
- `fd/af/components/guidecheckbox` → `abbviecloudforms/components/adaptiveForm/checkbox`
- `fd/af/components/guidebutton` → `abbviecloudforms/components/adaptiveForm/button`
- `fd/af/components/guidedropdownlist` → `abbviecloudforms/components/adaptiveForm/dropdown`
- `fd/af/components/guideradiobutton` → `abbviecloudforms/components/adaptiveForm/radiobutton`
- `fd/af/components/guidedatepicker` → `abbviecloudforms/components/adaptiveForm/datepicker`

### 3.5 Layout Components
- `fd/af/layouts/gridFluidLayout` → (remove, use `layout` attribute)
- `fd/af/layouts/gridFluidLayout2` → (remove, use `layout` attribute)
- `fd/af/layouts/defaultGuideLayout` → (remove)
- `fd/af/layouts/mobile/step` → (remove)

### 3.6 Conditional Component Mappings
- IF `name` contains "FirstName" (case-insensitive) AND `sling:resourceType` is textinput  
  THEN use `abbviecloudforms/components/adaptiveForm/firstname`
- IF `name` contains "LastName" (case-insensitive) AND `sling:resourceType` is textinput  
  THEN use `abbviecloudforms/components/adaptiveForm/lastname`
- IF `name` contains "Email" (case-insensitive) AND `sling:resourceType` is textinput  
  THEN use `abbviecloudforms/components/adaptiveForm/emailinput`
- IF `name` contains "Phone" (case-insensitive) AND `sling:resourceType` is textinput  
  THEN use `abbviecloudforms/components/adaptiveForm/telephoneinput`

---

## 4. Property Renames

### 4.1 CSS Properties
- `css` → `cssClass`

### 4.2 Data Binding
- `bindRef` → `dataRef`

### 4.3 Validation Properties
- `mandatory` → `required`
- `mandatoryMessage` → `mandatoryMessage` (keep as-is)
- `validateExpMessage` → `validateExpMessage` (keep as-is)

### 4.4 Length Constraints
- `maxChars` → `maxLength`
- `minLength` → `minLength` (keep as-is)

### 4.5 Value Properties
- `_value` → `value` (for text/draw components)
- `_value` → `default` (for input components)

### 4.6 Form Action
- `formaction` → `formAction` (case change)

---

## 5. Property Additions

### 5.1 Form Container (guideContainer)
- Add `fieldType="form"` if missing
- Add `specVersion="0.15.2"` if missing
- Add `title` from `jcr:title` if not present

### 5.2 Panel Components
- Add `fieldType="panel"` if missing
- Add `enabled="{Boolean}true"` if missing
- Add `readOnly="{Boolean}false"` if missing
- Add `repeatable="false"` if missing
- Add `wrapData="{Boolean}false"` if missing
- Add `hideTitle="true"` if panel has no visible title
- Add `layout="responsiveGrid"` if layout was gridFluidLayout

### 5.3 Text Input Fields
- Add `fieldType="text-input"` if missing
- Add `enabled="{Boolean}true"` if missing
- Add `readOnly="{Boolean}false"` if missing
- Add `hideTitle="false"` if missing
- Add `unboundFormElement="{Boolean}false"` if `dataRef` present

### 5.4 Text/Draw Components
- Add `fieldType="plain-text"` if missing
- Add `unboundFormElement="{Boolean}false"` if missing

### 5.5 All Components
- Add `visible="{Boolean}true"` if not explicitly set

---

## 6. Property Removals

### 6.1 Guide-Specific Properties (Remove)
- `guideNodeClass`
- `guideCss`
- `guideNodeClass`

### 6.2 Deprecated Properties (Remove)
- `assistPriority`
- `autofillFieldKeyword`
- `panelSetType`
- `validateOnStepCompletion`
- `useExistingAF`
- `enableLayoutLayer`
- `disableSwipeGesture`
- `enableFocusOnFirstField`
- `enableServerValidation`

### 6.3 Metadata Properties (Remove if not needed)
- `jcr:isCheckedOut`
- `jcr:uuid` (regenerated by repository)
- `admpPreviewWorkflowActivated`
- `admpPreviewWorkflowActivatedOn`

---

## 7. Version Updates

- **fd:version**: `1.1` → `2.1`
- **fd:version**: `1.0` → `2.1`

---

## 8. Data Cleansing

### 8.1 Title Cleanup
- Trim leading/trailing whitespace from `jcr:title`
- Example: `"Lastacaft Coupon "` → `"Lastacaft Coupon"`

### 8.2 Type Prefix Removal
- Remove `{Long}` prefix from numeric values
- Example: `maxChars="{Long}30"` → `maxLength="30"`

### 8.3 HTML Entity Normalization
- Keep HTML entities in value attributes as-is
- Ensure proper escaping: `&lt;`, `&gt;`, `&amp;`, `&quot;`

### 8.4 Mixin Types Cleanup
- `jcr:mixinTypes="[mix:versionable]"` → `jcr:mixinTypes="[]"` (CS manages versioning differently)

---

## 9. Format Conversions

### 9.1 Data Reference Format
- Convert `bindRef="/X/Y/Z"` to `dataRef="$.X.Y.Z"`
- Pattern: Replace leading `/` with `$.` and all `/` with `.`

### 9.2 Schema Type Conversion
- `schemaType="xmlschema"` → `schemaType="formdatamodel"`
- Remove `xsdRef` (FLAG as ambiguity - needs FDM mapping)
- Remove `xsdRootElement`
- Add `schemaRef` pointing to Form Data Model (FLAG as ambiguity)

### 9.3 Auto-Save Strategy
- `autoSaveStrategyType="fd/fp/components/actions/autosave/timebased"` → `fd:autoSaveStrategyType="time"`

---

## 10. Node Structure Changes

### 10.1 Remove Layout Child Nodes
- Remove `<layout>` child elements from panels
- Preserve layout type as `layout` attribute on parent if needed
- Example: If `layout/sling:resourceType="fd/af/layouts/gridFluidLayout"` → add `layout="responsiveGrid"` to parent

### 10.2 Remove Deprecated Containers
- Remove `<autoSaveInfo>` node entirely
- Remove `<signerInfo>` node entirely

### 10.3 Items Container
- `<items>` nodes remain but may need `sling:resourceType` removed

### 10.4 Rules Migration
- `<fd:rules>` structure changes between versions
- Keep rule content but FLAG for manual review
- `<fd:scripts>` → migrate to `<fd:events>` format (FLAG as ambiguity)

---

## 11. Ambiguity Flags

The following patterns trigger ambiguity flags for human review:

### 11.1 Reference Paths (Always Flag)
- `themeRef` - Theme paths differ between environments
- `xsdRef` - Schema must be converted to Form Data Model
- `fragRef` - Fragment paths need manual mapping
- `cssFileRef` - External CSS references need verification
- `clientLibRef` - Client library references may differ

### 11.2 Custom Actions (Always Flag)
- `actionType` containing "custom" - Custom submit actions need verification

### 11.3 External References (Always Flag)
- `thankyoupageurl` - Thank you page paths may differ
- `redirect` - Redirect URLs need verification

### 11.4 Complex Rules (Flag for Review)
- `fd:rules` with complex conditions
- `fd:scripts` with JavaScript code
- `fd:visible` rules with component references

---

## 12. Validation Rules Migration

### 12.1 Simple Validation
- `validateExpMessage` → keep as-is
- Convert `fd:validate` rule format (FLAG for review)

### 12.2 Validation Expression
- Add `validationExpression` attribute with simplified expression
- Example: `baseValidateFirstName($field.$value) == true()`

---

## 13. Responsive Settings

### 13.1 Preserve Responsive Breakpoints
- Keep `<cq:responsive>` node structure
- Keep `<default>`, `<phone>`, `<tablet>` child nodes
- Preserve `width` and `offset` values

---

## 14. Event Handlers

### 14.1 Form-Level Events
- Add `<fd:events>` node to `guideContainer` if rules exist
- Migrate `submitSuccess`, `submitError` handlers
- Add `custom_saveSuccess`, `custom_saveError` if applicable

---

## Rule Application Order

Rules are applied in the order listed above. **Later rules override earlier rules** when conflicts occur.

---

## Changelog

### v1.0.0 (2025-12-27)
- Initial rule set based on Lastacaft Coupon form migration
- Core property mappings for textbox, panel, container components
- Ambiguity detection for theme, schema, and fragment references
