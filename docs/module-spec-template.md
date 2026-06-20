# Module Spec — <module / story id>

> Write this **before** generating code. Keep it to one page. It is the brief the
> agent codes against and the basis for the acceptance tests.

## Purpose

One or two sentences: what this module does and why it exists.

## Scope

- **In:** what this story delivers.
- **Out:** what it explicitly does not (deferred to which sprint).

## Public interface

The functions/classes other modules call, with signatures and types. Keep the surface
small. Example:

```python
def lift_class(node: JavaClass, ctx: LiftContext) -> IRClass: ...
```

## IR contract touched

Which parts of `schemas/ir.schema.json` this reads or writes. Note any schema change
(and the `ir_version` bump + ADR if structural).

## Inputs / outputs

- Inputs: types, sources, preconditions.
- Outputs: types, side effects, postconditions.

## Dependencies

Internal modules and third-party libraries. Justify any new dependency.

## Acceptance tests

The concrete checks that prove this works (these become `tests/`):

- [ ] ...
- [ ] ...

## Risks / open questions

Anything the director should decide or be aware of.
