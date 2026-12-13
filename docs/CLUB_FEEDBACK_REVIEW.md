# Club feedback review

This review is a pre-implementation snapshot of public membership and display copy after club
feedback. It records source status and does not describe the final state of pages changed after
the review.

## Governing source

The published [niltc-bylaws-v2.0.docx](../site_src/members/downloads/niltc-bylaws-v2.0.docx)
supports these public facts:

- Applicants are at least 18 years old.
- Applicants complete an application process and require Board approval.
- Dues are due when an application is completed.
- A member in good standing has paid current dues and follows the bylaws.

The bylaws define Individual, Joint, Sustaining, Honorary, and Organizational categories. They
do not define a points system, a probationary category, a full-member threshold, show-credit
values, or a change in status based on show participation.

## Findings by page

| Page | Current claim or wording | Source status | Action needed |
| --- | --- | --- | --- |
| [Join](../site_src/join/index.md) | "Start your application" opens an email inquiry. A later paragraph says the formal application comes after a meeting. | The bylaws require an application process. The ordering of email, meeting, and formal application is not in the bylaws. | Label the form or email as a membership inquiry. Confirm the Board's current sequence before calling it an application. |
| [Join](../site_src/join/index.md) | Individual dues are $50 and joint dues are $75. | Current public-page claim. The bylaws say the Board announces annual dues, without amounts. | Confirm the amounts and effective year with the Board before retaining them as current. |
| [Join](../site_src/join/index.md) and [FAQ](../site_src/faq.md) | The service area says northern Illinois and southern Wisconsin. | Club feedback adds northwest Indiana. The bylaws do not limit geography. | Add northwest Indiana consistently. |
| [Join](../site_src/join/index.md) and [FAQ](../site_src/faq.md) | Quarterly meetings are "usually in the Schaumburg area." | The bylaws require quarterly general meetings and leave time and place to the Board. | Retain only if the current meeting practice is confirmed, or change to a contact-for-details statement. |
| Join | The Matchstick note says "I'd like to apply for the job of snack captain." | Editorial character prose with no operating source. | Remove or replace with club-provided wording if the club does not want AI-authored prose. |
| [About](../site_src/about/index.md) | "Beginning in 2027" the club uses NILBC. | Supported by active project records and site-wide rename treatment. | Keep. |
| [About](../site_src/about/index.md) | Formation, attendance, and archival-history statements. | Each includes a linked show record or original announcement. | Retain. Review any new historical prose against its linked source. |
| [FAQ](../site_src/faq.md) | The club has retired 9-volt track and runs battery-powered trains. | Repeated in [power-distribution-through-brick-built-roads.md](../site_src/standards/power-distribution-through-brick-built-roads.md). | Retain as an established current standard. |
| [Member resources](../site_src/members/index.md) | A coordinator assigns space and track placement. | Operational guidance. No published governing source found. | Confirm with show coordinators before expanding the statement into a membership requirement. |
| [Track specifications](../site_src/standards/track-specifications.md) | Each member supplies both mainlines across their tables. | Published current standard and the direct basis for the requested new member guidance. | Add the supplied club guidance for loaner track at first shows, required personal track afterward, and table-depth examples. Do not alter the dimensions without a track lead's review. |

## Unresolved membership policy

No definitive points policy was found in the current site, the prior NILTC site, the local Discord
export, or the published bylaws. The site should not state how points earn full membership until
the Board supplies all of the following:

- Activities that receive points.
- Points earned for each activity.
- Required total and any time window.
- The exact status earned at the threshold.
- Board approval, dues, and other conditions that still apply.
- The owner and review date for future updates.

## Content needed from the club

The archived June 21, 2022 membership page lists $50 individual and $75 joint dues and
describes inviting prospective members to a meeting. These are documented historical
details. Article IV of the bylaws calls for an annual Board recommendation and supplies
no dollar amounts. Join and FAQ now direct readers to the club for current details.

- The approved membership application workflow and receiving email address.
- Current dues and their effective year.
- The points policy above, if it is active.
- Public-release approval, source links, and short member-authored captions for social or set-draft
  photographs.

## Delivery and archive follow-up

- **Email delivery.** The inquiry uses the published mailbox, `niltc.contact@gmail.com`.
  The applicant sends the prepared message from their mail app. Automatic delivery requires
  a club-owned form endpoint and confirmation of the recipient for formal applications.
- **Social photos.** About includes a credited 2004 club meeting photo. The January 2023
  set-draft post documents the activity, but the five candidate draft photos are marked
  private reference. Use a club-cleared selection with its credit for the draft itself.
- **Track render.** The [double-straight model](../site_src/assets/models/track_double_straight.ldr)
  uses the LDraw parts supplied with BrickLink Studio. Both standards pages use the same
  [rendered baseplate](../site_src/assets/images/standards/track_double_straight.webp).
  Its ballast illustrates one way to achieve the club's two-plate height.
  To regenerate the image on a Mac with Studio 2.0 installed and `povray` and `cwebp` on the path, run
  `source source_me.sh && python3 devel/render_track_model.py site_src/assets/models/track_double_straight.ldr site_src/assets/images/standards/track_double_straight.webp`.
- **Historical copy.** See the [show prose review](SHOW_PROSE_REVIEW.md) for the archive
  scan, removals, and claims that still need a club or venue source.
