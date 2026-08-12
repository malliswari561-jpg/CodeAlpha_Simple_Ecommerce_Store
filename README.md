# MiniMart — Simple E-commerce Store

## ఎలా ప్రారంభించాలి

1. ఈ folder లో `index.html` పై double-click చేయండి.
2. Website Chrome/Edge లో open అవుతుంది.
3. `Add to Cart` నొక్కి products cart లో పెట్టండి.
4. పై భాగంలో **Account** నొక్కి **Create account** ఎంచుకోండి.
5. పేరు, email, password ఇచ్చి register అవ్వండి.
6. Cart లో **Proceed to Checkout** నొక్కి order place చేయండి.
7. **My Orders** లో మీ placed orders కనిపిస్తాయి.

## ఇందులో ఉన్న features

- Product listing
- Product photo, price, description
- Search
- Add/remove cart items
- Register and login
- Checkout / order processing
- Order history

## Database గురించి

ఈ మొదటి version లో browser యొక్క `localStorage` ని చిన్న database లాగా వాడాం. అందువల్ల users, cart, orders మీ browser లో save అవుతాయి. Browser data clear చేస్తే అవి తొలగిపోతాయి.

తర్వాతి stage లో Node.js + Express మరియు MongoDB వాడి నిజమైన backend database పెడతాం.
