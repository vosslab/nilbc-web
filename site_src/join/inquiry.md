---
title: Membership inquiry
description: Prepare an email to the club about membership and what you build.
---

# Membership inquiry

![WE WANT YOU. Matchstick tips forward beneath Uncle Sam's hat, pointing a brick claw at the reader.](../assets/images/brand/matchstick-we-want-you.webp){ width="320" height="400" }

Use this form to prepare a message, then send it from your email app.

<form class="membership-inquiry" action="mailto:niltc.contact@gmail.com?subject=Membership%20inquiry" method="post" enctype="text/plain" aria-labelledby="membership-inquiry-heading">
  <h2 id="membership-inquiry-heading">Tell us about your experience with building</h2>
  <p>An asterisk (*) marks each required field.</p>
  <p><label for="membership-name">Name <span aria-hidden="true">*</span></label><input id="membership-name" name="name" autocomplete="name" required></p>
  <p><label for="membership-email">Email <span aria-hidden="true">*</span></label><input id="membership-email" name="email" type="email" autocomplete="email" autocapitalize="none" autocorrect="off" spellcheck="false" required></p>
  <p><label for="membership-age">Age <span aria-hidden="true">*</span></label><input id="membership-age" name="age" type="number" min="18" inputmode="numeric" autocomplete="off" required aria-describedby="membership-age-note"><span id="membership-age-note">This form is for builders 18 and older.</span></p>
  <p><label for="membership-area">Where do you live?</label><input id="membership-area" name="area" autocomplete="address-level2" placeholder="City or area"></p>
  <p><label for="membership-theme">Favorite building theme</label><input id="membership-theme" name="favorite_theme" autocomplete="off" placeholder="Trains, castles, space..."></p>
  <p><label for="membership-builds">What do you build? <span aria-hidden="true">*</span></label><textarea id="membership-builds" name="builds" rows="5" required aria-describedby="membership-builds-note"></textarea><span id="membership-builds-note">You can include current projects or links to photos and videos.</span></p>
  <div class="membership-inquiry__actions">
    <button type="submit" class="md-button md-button--primary">Prepare membership email</button>
    <button type="button" class="md-button" data-copy-inquiry hidden>Copy message</button>
  </div>
  <p class="membership-inquiry__status" role="status"></p>
  <div data-inquiry-draft hidden>
    <label for="membership-inquiry-draft">Email message</label>
    <textarea id="membership-inquiry-draft" rows="6" readonly></textarea>
  </div>
</form>

You can send your message to
[niltc.contact@gmail.com](mailto:niltc.contact@gmail.com?subject=Membership%20inquiry).

[Membership details](index.md) · [Club FAQ](../faq.md) · [Meet members at a show](../shows/index.md)
