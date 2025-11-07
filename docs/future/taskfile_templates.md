# Taskfile Templates Distribution

## Problem Statement

The taskfiles system (Taskfile.yml + taskfiles/\*.yml) is designed for reuse across projects. Users should be able to adopt this system and customize it for their needs. However, these files don't fit the traditional Python package distribution model since they're meant to be copied and edited, not imported.

## Current Situation

- Taskfiles are project-specific configuration files
- Users need to copy them to their project and customize
- No standardized distribution mechanism
- Current approach: "copy from GitHub" (manual, error-prone)

## Proposed Solutions

### Option 1: Cookiecutter/Copier Template (Industry Standard)

Create a separate template repository using Cookiecutter or Copier.

**Implementation:**

```bash
# User runs:
cookiecutter gh:royw/taskfile-template
# or
copier copy gh:royw/taskfile-template my-project
```

**Structure:**

```
taskfile-template/
├── cookiecutter.json          # Template variables
├── {{cookiecutter.project_name}}/
│   ├── Taskfile.yml
│   ├── taskfiles/
│   │   ├── Taskfile-git.yml
│   │   ├── Taskfile-test.yml
│   │   └── ...
│   ├── pyproject.toml
│   └── README.md
```

**Pros:**

- Interactive prompts for customization (project name, Python version, etc.)
- Can update templates later with `copier update`
- Industry standard for project templates
- Can include the taskfiles + other boilerplate (pyproject.toml, .gitignore, etc.)
- Supports multiple template variants

**Cons:**

- Requires separate repository
- Users need to install cookiecutter/copier
- More complex maintenance

**Best for:** Full project scaffolding with taskfiles as part of a larger template

______________________________________________________________________

### Option 2: Dedicated CLI Command in taskfile-help

Add a subcommand to taskfile-help itself to initialize taskfiles.

**Implementation:**

```bash
taskfile-help init [--template python|go|rust|minimal]
taskfile-help init --output ./taskfiles/
taskfile-help init --force  # Overwrite existing files
```

**Features:**

- Multiple template variants (minimal, full, language-specific)
- Interactive mode for customization
- Dry-run mode to preview changes
- Update existing installations

**Pros:**

- Users already have taskfile-help installed
- No additional dependencies
- Can offer different templates for different languages/frameworks
- Easy to maintain alongside the main tool
- Versioned with taskfile-help releases

**Cons:**

- Adds complexity to taskfile-help
- Scope creep (tool becomes template manager)
- May not fit all project types

**Best for:** Quick taskfile setup for existing projects

______________________________________________________________________

### Option 3: GitHub Template Repository

Create a template repository that users can use via GitHub's "Use this template" feature.

**Implementation:**

```
Repository: https://github.com/royw/taskfile-template
- Mark as "Template repository" in GitHub settings
- Users click "Use this template" button
- Creates new repo with taskfiles structure
```

**Structure:**

```
taskfile-template/
├── Taskfile.yml
├── taskfiles/
│   ├── Taskfile-docs.yml
│   ├── Taskfile-env.yml
│   ├── Taskfile-format.yml
│   ├── Taskfile-git.yml
│   ├── Taskfile-lint.yml
│   ├── Taskfile-metrics.yml
│   ├── Taskfile-release.yml
│   ├── Taskfile-test.yml
│   └── Taskfile-version.yml
├── pyproject.toml
├── .python-version
├── .python-versions
└── README.md
```

**Pros:**

- GitHub native, familiar workflow
- Users get a full project structure
- Can fork and customize
- No additional tooling required
- Easy to discover and use

**Cons:**

- Creates a new repository (may not fit existing projects)
- No interactive customization
- Manual search/replace for project-specific values
- No update mechanism

**Best for:** Starting new projects from scratch

______________________________________________________________________

### Option 4: Package Data + CLI Command (Hybrid) **RECOMMENDED**

Include taskfiles as package data in taskfile-help, expose via CLI command.

**Implementation:**

```python
# Package structure
taskfile_help/
├── templates/
│   ├── minimal/
│   │   ├── Taskfile.yml
│   │   └── taskfiles/
│   │       ├── Taskfile-test.yml
│   │       └── Taskfile-lint.yml
│   ├── full/
│   │   ├── Taskfile.yml
│   │   └── taskfiles/
│   │       ├── Taskfile-docs.yml
│   │       ├── Taskfile-env.yml
│   │       ├── Taskfile-format.yml
│   │       ├── Taskfile-git.yml
│   │       ├── Taskfile-lint.yml
│   │       ├── Taskfile-metrics.yml
│   │       ├── Taskfile-release.yml
│   │       ├── Taskfile-test.yml
│   │       └── Taskfile-version.yml
│   └── python/  # Language-specific variants
│       └── ...

# CLI commands
taskfile-help init                    # Interactive mode
taskfile-help init --template minimal # Use minimal template
taskfile-help init --template full    # Use full template
taskfile-help init --output ./taskfiles/  # Custom output directory
taskfile-help init --force            # Overwrite existing files
taskfile-help init --dry-run          # Preview changes
taskfile-help list-templates          # Show available templates
```

**Features:**

- Template variables: `{{APP_NAME}}`, `{{PYTHON_VERSION}}`, etc.
- Interactive prompts for customization
- Merge mode: only add missing files
- Update mode: refresh templates while preserving customizations
- Validation: check for conflicts before writing

**Pros:**

- Bundled with the tool (no separate repo needed)
- Versioned with releases (users get latest templates)
- Can be updated when user updates taskfile-help
- Works for both new and existing projects
- No additional dependencies
- Templates tested alongside the tool

**Cons:**

- Increases package size slightly
- Need to handle template updates carefully (don't overwrite user customizations)
- Requires thoughtful UX for merge/update scenarios

**Best for:** Most use cases - both new projects and adding taskfiles to existing projects

______________________________________________________________________

### Option 5: Documentation with Copy-Paste Snippets

Document well-structured examples in the documentation with copy-paste snippets.

**Implementation:**

- Create comprehensive documentation page
- Include complete, working examples
- Provide downloadable ZIP files
- Link to example repositories

**Pros:**

- No extra tooling needed
- Users see exactly what they're getting
- Easy to maintain
- Works for all project types
- No version compatibility issues

**Cons:**

- Manual process (error-prone)
- No customization assistance
- No update mechanism
- Harder to discover

**Best for:** Simple cases, documentation-first approach

______________________________________________________________________

## Recommendation

**Option 4 (Package Data + CLI Command)** is the best choice because:

1. **Natural Extension**: Fits naturally with taskfile-help's purpose
1. **Versioned**: Templates are versioned with the tool
1. **Accessible**: Users already have taskfile-help installed
1. **Flexible**: Supports multiple templates and customization
1. **Updatable**: Can refresh templates without losing customizations
1. **No Dependencies**: No additional tools required

## Implementation Plan

### Phase 1: Basic Template Export

1. Add `templates/` directory to package
1. Include minimal and full template variants
1. Implement `taskfile-help init` command
1. Support `--template`, `--output`, `--force` flags

### Phase 2: Interactive Mode

1. Add interactive prompts for customization
1. Template variable substitution (APP_NAME, PYTHON_VERSION, etc.)
1. Dry-run mode to preview changes
1. Conflict detection and resolution

### Phase 3: Update Support

1. Implement smart merge (preserve user customizations)
1. Add `taskfile-help update-templates` command
1. Show diff before applying updates
1. Backup mechanism for safety

### Phase 4: Template Variants

1. Add language-specific templates (Python, Go, Rust, Node.js)
1. Add framework-specific templates (Django, FastAPI, etc.)
1. Community template contributions
1. Template registry/marketplace

## Alternative: Hybrid Approach

Combine multiple options:

- **Option 4** for quick setup in existing projects
- **Option 3** for new project scaffolding
- **Option 5** for documentation and examples

This gives users flexibility to choose the approach that fits their workflow.

## Next Steps

1. Decide on primary approach
1. Create proof-of-concept implementation
1. Gather user feedback
1. Iterate on UX and features
1. Document usage patterns
1. Consider community contributions

## Open Questions

1. How to handle template updates without overwriting user customizations?
1. Should templates include other files (pyproject.toml, .gitignore, etc.)?
1. How to support community-contributed templates?
1. Should there be a template validation/testing framework?
1. How to handle breaking changes in template structure?

## References

- [Cookiecutter Documentation](https://cookiecutter.readthedocs.io/)
- [Copier Documentation](https://copier.readthedocs.io/)
- [GitHub Template Repositories](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-template-repository)
- [Python Package Data](https://setuptools.pypa.io/en/latest/userguide/datafiles.html)
