# Feature: [Feature Name]

**Status:** Proposed | In Progress | Completed | Cancelled
**Created:** YYYY-MM-DD
**Author:** [Name]
**Branch:** feature/[feature-name]

---

## Overview

Brief description of what this feature does.

**User Story:**
> As a [type of user], I want to [goal] so that [benefit].

## Motivation

### Problem

What problem does this solve?

### Goals

What do we want to achieve?

- Goal 1
- Goal 2
- Goal 3

### Non-Goals

What is explicitly out of scope?

- Non-goal 1
- Non-goal 2

## Design

### High-Level Architecture

```
[Diagram or description of how this fits into the system]
```

### Components

**New Components:**
- Component A: Description
- Component B: Description

**Modified Components:**
- Existing Component X: What changes

### API Design

```python
# Example usage
from ravenswood.feature import NewFeature

feature = NewFeature(config={'key': 'value'})
result = feature.execute()
```

**New Classes/Functions:**

```python
class NewFeature:
    """
    Brief description.

    Args:
        config: Configuration dict

    Example:
        >>> feature = NewFeature(config={})
        >>> result = feature.execute()
    """
    def __init__(self, config: dict):
        pass

    def execute(self) -> Result:
        """Execute the feature."""
        pass
```

### Configuration

**New Config Options:**

```yaml
# config/feature.yaml
feature:
  enabled: true
  option1: value1
  option2: value2
```

### Database Changes

**Schema Changes:**

```sql
-- New tables
CREATE TABLE new_table (
    id VARCHAR(50) PRIMARY KEY,
    ...
);

-- Modified tables
ALTER TABLE existing_table ADD COLUMN new_column VARCHAR(255);
```

## Implementation Plan

### Tasks

- [ ] Design review
- [ ] Implement core functionality
- [ ] Write unit tests
- [ ] Write integration tests
- [ ] Update documentation
- [ ] Add examples
- [ ] Performance testing
- [ ] Security review

### Milestones

**Milestone 1: Core Implementation** (Week 1)
- [ ] Task A
- [ ] Task B

**Milestone 2: Testing & Polish** (Week 2)
- [ ] Task C
- [ ] Task D

**Milestone 3: Documentation & Release** (Week 3)
- [ ] Task E
- [ ] Task F

## Testing

### Unit Tests

```python
def test_feature_basic():
    """Test basic functionality."""
    feature = NewFeature(config={})
    result = feature.execute()
    assert result.success == True
```

### Integration Tests

How to test this feature end-to-end.

### Manual Testing

Steps to manually verify:

1. Step 1
2. Step 2
3. Expected outcome

## Documentation

### User-Facing Documentation

- [ ] Update README
- [ ] Create guide in docs/guides/
- [ ] Add API reference
- [ ] Update changelog

### Code Documentation

- [ ] Docstrings for all public functions
- [ ] Inline comments for complex logic
- [ ] Type hints

## Migration

### Breaking Changes

Are there any breaking changes?

- Change 1: Impact and migration path
- Change 2: Impact and migration path

### Migration Guide

How do users migrate to this feature?

```python
# Before
old_way()

# After
new_way()
```

## Performance

### Expected Impact

- Performance improvement: X%
- Memory usage: +Y MB
- Storage: +Z GB

### Benchmarks

```
Benchmark results:
  Operation A: 100ms → 50ms (50% faster)
  Operation B: 200MB → 180MB (10% less memory)
```

## Security

### Security Considerations

- Consideration 1
- Consideration 2

### Security Review

- [ ] Input validation
- [ ] Authentication/authorization
- [ ] Data encryption
- [ ] Audit logging

## Rollout

### Deployment Plan

1. Deploy to dev environment
2. Run smoke tests
3. Deploy to staging
4. Run full test suite
5. Deploy to production
6. Monitor for issues

### Feature Flags

```yaml
features:
  new_feature:
    enabled: false  # Start disabled
    rollout_percentage: 0
```

### Monitoring

What to monitor:

- Metric 1: Expected range
- Metric 2: Expected range
- Error rate: < 0.1%

### Rollback Plan

How to rollback if issues occur:

1. Disable feature flag
2. Revert database migrations (if any)
3. Restore previous version

## Dependencies

### Internal Dependencies

- Depends on: Component X v1.2
- Required by: Component Y

### External Dependencies

- Library A >= 2.0
- Service B API v3

## Open Questions

- Question 1?
- Question 2?

## References

- Related issue: #123
- Design doc: link
- Prototype: link
- Discussion: link

---

**Last Updated:** YYYY-MM-DD
**Reviewer:** [Name]
