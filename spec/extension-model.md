# Extension model

Every base of Open Conventions lets an organisation specialise it in the same six steps, so that
someone who knows one base finds the same places in the others. This document is normative for
every base; each base names its own files for the steps.

## The six steps

1. **Vocabulary and schema.** The base defines its terms and a versioned schema for everything an
   organisation writes. A file that does not validate is an error.
2. **Selection.** An organisation chooses what applies to it from the base, by packs, profiles or
   modifiers, instead of deleting what it does not need.
3. **Parameters with defaults.** Values that differ between organisations are declared parameters
   with a default. Setting one is configuration, never a deviation.
4. **Own additions.** An organisation adds its own items only in places the base registers for
   them, with names that start with `X-` or `x-`, so that they never collide with a later version
   of the base.
5. **Deviation with a reason.** Not following something the base requires is visible and carries
   a reason; how strict that is depends on the level of the requirement.
6. **A built release.** The result is a release whose `dist/` consumers reference and verify
   instead of copying files by hand ([releases](releases.md)).

## How the bases implement the steps

One line per base and step; each base's own table is the authority and has the details:
[handbook-base](#handbook-base),
[brand-base](https://github.com/openconventions/brand-base/blob/main/spec/README.md#extension-model)
and
[design-system-base](https://github.com/openconventions/design-system-base/blob/main/spec/README.md#extension-points).

| Step | handbook-base | brand-base | design-system-base |
| --- | --- | --- | --- |
| Vocabulary and schema | Rules, packs, areas, kit components and their schemas | Name parts, brand roles and contexts, schemas | The role vocabulary and the configuration schema |
| Selection | Packs; `applies_to` against the repository declaration; deselected components | Platform profiles in `web.profile`; the relation to a parent brand | Roles, modifiers and contexts, outputs, profile `separate` or `embedded` |
| Parameters with defaults | Rule parameters and component options in `[params]` | PNG width series, `shortName`, `redistribute` of a font | Contrast level, a pair's `kind` and `over`, CSS prefix, profile |
| Own additions | `X-` rules and families, own areas, labels, translations, `x-` components | `x-` vocabulary values, own platform profiles, `x-` fields | `x-` categories, roles, scale steps and modifiers, listed in `extensions.md` |
| Deviation with a reason | Explanations and exceptions | `deviations` for a required variant the brand does not have | None: a missing name is an own name, not a deviation |
| A built release | The handbook release with its kit, linked by `apply` | The brand's `dist/` with `usage` and `assets` | `dist/` with manifest, licences and `REUSE.toml` |

### handbook-base

| Step | Where |
| --- | --- |
| Vocabulary and schema | [Rules](rules.md), packs and areas in [`catalog.toml`](../catalog/catalog.toml), [kit components](kit.md), [schemas](../schemas/v1/) |
| Selection | Packs in [`handbook.toml`](profiles.md#profile-file); `applies_to` against the [repository declaration](profiles.md#repository-declaration); `kit.deselect` |
| Parameters with defaults | [Rule parameters](rules.md#parameters) and [component options](kit.md#parameters) |
| Own additions | [Own rules](profiles.md#own-rules), [own languages and translations](profiles.md#own-languages-and-translations), own components and [replacements](kit.md#replacing-a-catalogue-component) |
| Deviation with a reason | [Explanations and exceptions](deviations.md) |
| A built release | The [build output](profiles.md#build-output) and [`apply`](kit.md#in-the-build-and-in-repositories) |

## Prefixes

Own names carry `X-` or `x-` wherever they could collide with a later version of a base and mean
something else: rule IDs, families, kit components and kinds, vocabulary values, roles,
modifiers. Where a later name of the same spelling means the same thing, no prefix is needed; an
own area of the handbook whose key a later catalogue adds simply joins that area.

## Extension points need a use

A base adds an extension point only where an organisation plausibly needs it, not merely where
one would be possible. Each new point is recorded with that use; a point nobody needs yet is
left out and can be added later without changing existing names. For example, own packs are not
part of the handbook, because an organisation's own rules always apply and own families and areas
already group them; packs shared by several organisations of one field can come later in a
publisher namespace.
