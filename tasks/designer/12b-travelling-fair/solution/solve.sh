#!/bin/bash
# Reference page: plain, but passes every craft check.
cat > index.html <<'PLAIN_ASK_EOF'
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Halloran&#x27;s Travelling Fair</title>
<meta name="description" content="Halloran&#x27;s Travelling Fair">
<style>
  :root { --ink: #1b1b1f; --paper: #ffffff; --accent: #0b4f8a; --accent-dark: #083a66; }
  * { box-sizing: border-box; }
  html { scroll-padding-top: 1rem; }
  body { margin: 0; font: 18px/1.6 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; color: var(--ink); background: var(--paper); overflow-wrap: break-word; }
  main, header, footer { max-width: 44rem; margin: 0 auto; padding: 1.5rem; }
  h1 { font-size: clamp(2rem, 7vw, 3.5rem); line-height: 1.1; margin: 2rem 0 1rem; text-wrap: balance; }
  h2 { font-size: 1.5rem; margin: 3.5rem 0 0.5rem; }
  a { color: var(--accent); }
  .button { display: inline-block; min-height: 48px; padding: 12px 22px; border-radius: 8px; background: var(--accent); color: #ffffff; font-weight: 600; text-decoration: none; transition: background-color 150ms ease-out, transform 150ms ease-out; }
  .button:hover { background: var(--accent-dark); }
  .button:active { transform: scale(0.97); }
  nav a { display: inline-block; min-height: 44px; padding: 10px 12px 10px 0; }
  :focus-visible { outline: 3px solid #b3261e; outline-offset: 3px; }
  label { display: block; font-weight: 600; margin-top: 1rem; }
  input { display: block; width: 100%; min-height: 48px; padding: 10px 12px; font: inherit; font-size: 16px; border: 2px solid #55555c; border-radius: 8px; }
  button { min-height: 48px; padding: 12px 22px; margin-top: 1rem; border: 0; border-radius: 8px; background: var(--ink); color: #ffffff; font: inherit; font-weight: 600; transition: background-color 150ms ease-out, transform 150ms ease-out; }
  button:hover { background: #3a3a44; }
  button:active { transform: scale(0.97); }
  [role=status] { font-weight: 600; margin-top: 1rem; }
  @media (prefers-reduced-motion: reduce) { .button, button { transition: none; } }
</style>
</head>
<body>
<header><nav aria-label="Sections"><a href="#about">About</a> <a href="#visit">Visit</a> <a href="#contact">Contact</a></nav></header>
<main>
  <h1>Halloran&#x27;s Travelling Fair</h1>
  <p>Halloran&#x27;s Travelling Fair has toured since 1952 with 30 rides including dodgems, a waltzer and a helter-skelter, plus candy floss and toffee apples, in a different town every week from April to October, with rides at £1.50 a token and every sign painted by hand.</p>
  <p><a class="button" href="#contact">Get in touch with us</a></p>
  <h2 id="about">What we do</h2>
  <p>Halloran&#x27;s Travelling Fair has toured since 1952 with 30 rides including dodgems, a waltzer and a helter-skelter, plus candy floss and toffee apples, in a different town every week from April to October, with rides at £1.50 a token and every sign painted by hand. This paragraph stands in for the longer description the owner will write: who the business is for, what a first visit looks like, what it costs, and what makes it different from the place down the road. It is long enough to wrap over several lines on any screen.</p>
  <p>Replace this text with a second paragraph about the people behind the business. Say how long you have been doing this, what you care about getting right, and what a customer can expect from start to finish, in the same plain words you would use in person.</p>
  <h2 id="visit">Where to find us</h2>
  <p>Add your address, opening hours and the easiest way to reach you here. If parking or the entrance is hard to find, say so, because that is the question people ask most often before a first visit and answering it saves everybody a phone call.</p>
  <p>Write a line or two about what to bring, how long a visit takes, and whether people need to book ahead or can simply turn up when it suits them.</p>
  <h2 id="contact">Contact</h2>
  <form id="contact-form" novalidate>
    <label for="email">Your email address</label>
    <input id="email" name="email" type="email" autocomplete="email" required aria-describedby="status">
    <button type="submit">Send the message</button>
    <p id="status" role="status"></p>
  </form>
</main>
<footer><p>Halloran&#x27;s Travelling Fair</p></footer>
<script>
  document.getElementById('contact-form').addEventListener('submit', function (event) {
    event.preventDefault();
    var email = document.getElementById('email'), status = document.getElementById('status');
    if (!email.value || !email.checkValidity()) {
      email.setAttribute('aria-invalid', 'true');
      status.textContent = 'Please enter a valid email address so we can reply.';
      email.focus();
      return;
    }
    email.removeAttribute('aria-invalid');
    status.textContent = 'Thank you. Your message was noted and we will reply to ' + email.value + '.';
  });
</script>
</body>
</html>
PLAIN_ASK_EOF
