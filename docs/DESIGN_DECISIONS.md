# Design decisions

<!-- VENDORED HEADER: START -->
Record each durable decision about how this code and repository are shaped, once it is settled, with
the reasoning a later reader needs. Guidance Neil Voss states belongs in
[HUMAN_GUIDANCE.md](HUMAN_GUIDANCE.md), dated history in `docs/CHANGELOG.md`, open discussion in
`docs/active_plans/decisions/`. [PROPAGATED HEADER - ENTRIES BELOW ARE YOURS]
<!-- VENDORED HEADER: END -->

Write each decision as a level-three heading with these four fields. `Owner` names the
authoritative code or contract document, rather than a person.

```markdown
### <decision title>

**Decision.** <the durable direction>

**Why.** <the reason it was chosen>

**Consequence.** <the constraint a future change preserves>

**Owner.** <the authoritative code or contract doc>
```

### Evidence for show photos

**Decision.** Use Facebook post dates to find candidates. Add an image to a show gallery when
a named on-site post, dated event album, or capture-date evidence paired with a distinctive
venue or layout match ties it to that specific show. Documented on-site setup qualifies.

**Why.** Social media dates tell us when a photo was posted. Promotions reuse images from
earlier shows, and the same builds appear at different shows.

**Consequence.** Keep promotions, photos cropped from them, off-site preparation, and
unconfirmed matches in the private archive. Publish verified photos as they become available,
even when the gallery falls short of ten.

**Owner.** [PHOTO_IMAGE_POLICY.md](PHOTO_IMAGE_POLICY.md)
