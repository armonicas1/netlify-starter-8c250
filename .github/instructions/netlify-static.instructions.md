---
applyTo: "**/*.{html,css,js}"
---

# Netlify Static Site Instructions

## General Rules
- Keep changes minimal and focused
- No new build tooling or complex dependencies
- Preserve SPA behavior: do not break deep links or routing
- Test changes locally before committing

## HTML Files
- Maintain semantic HTML structure
- Keep meta tags for SEO and social sharing
- Ensure accessibility with proper alt texts and ARIA labels
- Validate HTML5 compliance

## CSS Files
- Use responsive design principles
- Follow BEM or similar naming conventions
- Minimize CSS for performance
- Avoid CSS frameworks unless already in use

## JavaScript Files
- Keep code simple and readable
- Use modern ES6+ features when appropriate
- Handle errors gracefully
- Avoid heavy libraries or frameworks

## Deployment
- Changes deploy automatically via Netlify
- Monitor build logs for any issues
- Update netlify.toml only if necessary for redirects/routing