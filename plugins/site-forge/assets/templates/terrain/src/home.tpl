<!-- terrain: the homepage body and the ONE source of the chrome.
     build.py cuts the parts between the at-sign markers below, stamps util,
     nav, foot and actbar onto every page, and writes the head itself, so no two pages
     can drift. Tokens: {{key}} reads site.json (dotted keys work), {{i:name}} inlines a
     Phosphor icon from src/icons/, {{wave}} and {{seal}} are drawn by build.py.
     data-needs="key" drops the element when that site.json value is empty.
     Chrome links are ABSOLUTE (/#how, /contact/): the same bar ships on 19 pages.
     The copy below is a worked example for a lawn crew. Rewrite every line from the
     client's own words and facts before a build is shown to anyone: the process claims
     (photo quotes, same-day numbers, recurring rates) are examples until the client confirms them. -->
<!--@util-->
<nav class="util" aria-label="Quick links">
  <div class="wrap">
    <a href="/service-areas/">{{i:map-pin}} <span class="util-t">Service Areas</span></a>
    <a href="/#reviews" data-needs="reviews">{{i:star-fill}} <span class="util-t">Reviews</span></a>
    <a href="/#how">{{i:list-checks}} <span class="util-t">How It Works</span></a>
    <a href="tel:{{phone_e164}}">{{i:phone}} <span class="util-t">{{phone}}</span></a>
  </div>
</nav>
<!--@/util-->
<!--@nav-->
<nav class="nav" id="nav" aria-label="Main">
  <div class="wrap">
    <a class="logo" href="/">
      <img src="/assets/icon-192.png" alt="">
      <span><b>{{short_name}}</b> <small>{{tagline}}</small></span>
    </a>
    <ul class="menu" id="menu">
      <li><a href="/about/">Why Us {{i:caret-down|car}}</a>
        <ul class="drop">
          <li><a href="/about/">About {{short_name}}</a></li>
          <li><a href="/#how">How it works</a></li>
          <li data-needs="reviews"><a href="/#reviews">Reviews</a></li>
          <li><a href="/gallery/">Gallery</a></li>
        </ul></li>
      <li><a href="/lawn-care/">Lawn Care {{i:caret-down|car}}</a>
        <ul class="drop">
          <li><a href="/lawn-care/">All lawn care</a></li>
          <li><a href="/lawn-care/mowing-edging/">Mowing and edging</a></li>
          <li><a href="/lawn-care/shrub-trimming/">Shrub trimming</a></li>
          <li><a href="/mulch-and-beds/">Mulch and flower beds</a></li>
        </ul></li>
      <li><a href="/tree-care/">Tree Care {{i:caret-down|car}}</a>
        <ul class="drop">
          <li><a href="/tree-care/">All tree care</a></li>
          <li><a href="/tree-care/tree-trimming/">Tree trimming</a></li>
          <li><a href="/tree-care/palm-trimming/">Palm trimming</a></li>
          <li><a href="/tree-care/storm-cleanup/">Storm cleanup</a></li>
        </ul></li>
      <li><a href="/cleanups/">Cleanups {{i:caret-down|car}}</a>
        <ul class="drop">
          <li><a href="/cleanups/">All cleanups</a></li>
          <li><a href="/cleanups/junk-removal/">Junk removal</a></li>
          <li><a href="/cleanups/pressure-washing/">Pressure washing</a></li>
        </ul></li>
      <li><a href="/service-areas/">Service Areas</a></li>
    </ul>
    <div class="nav-cta">
      <a class="phone-pill" href="tel:{{phone_e164}}">{{i:phone}} {{phone}}</a>
      <a class="btn btn-accent" href="/contact/">Contact Us</a>
      <button class="burger" id="burger" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="menu"><span></span><span></span><span></span></button>
    </div>
  </div>
</nav>
<!--@/nav-->
<!--@main-->
<header class="hero">
  <div class="hero-bg"><img src="/assets/img/hero.jpg" alt="" fetchpriority="high"></div>
  <div class="wrap">
    <h1><span class="eyebrow">{{name}} in {{locality}}</span><span class="sr">: </span>The Whole Yard, Handled by One Crew</h1>
    <p class="lede">We turn overgrown, neglected yards back into clean, cut and edged outdoor space you’ll actually use on the weekend.</p>
    <div class="hero-btns">
      <a class="btn btn-accent" href="#quote">Get a Free Estimate</a>
      <a class="btn btn-ghost" href="tel:{{phone_e164}}">{{i:phone}} {{phone}}</a>
    </div>
  </div>
  {{seal}}
  {{wave}}
</header>

<!-- split 1: circle mask + a floating proof card. The card prints site.json's proof, a confirmed fact -->
<section class="band">
  <div class="wrap split">
    <div class="media rv">
      <div class="m-circle"><img src="/assets/img/mowing.jpg" alt="A freshly mowed and edged lawn" loading="lazy"></div>
      <div class="float-card float-proof">
        <span class="fp-label">{{proof.label}}</span>
        <span class="fp-value">{{proof.value}}</span>
      </div>
    </div>
    <div class="rv">
      <h2>Don’t Chase Three Trades. Book One Crew.</h2>
      <p class="muted">Whether it’s a lawn that got away from you over the wet season or a property that needs a full reset, one visit covers the cut, the trees, the beds and the haul-off.</p>
      <ul class="dots">
        <li><span class="dot"></span><div><b>A Price Before Anyone Shows Up</b> <p>Text a photo of the yard and the number comes back in the same thread. There’s no walkthrough to schedule.</p></div></li>
        <li><span class="dot"></span><div><b>One Crew for the Whole Property</b> <p>Mowing, tree trimming, mulch, pressure washing and junk removal on the same visit and the same invoice.</p></div></li>
        <li><span class="dot"></span><div><b>Recurring Visits Keep Their Rate</b> <p>Weekly and every-other-week visits stay at the agreed price instead of being quoted fresh each time.</p></div></li>
      </ul>
      <a class="btn btn-accent" href="#quote">Get a Free Estimate</a>
    </div>
  </div>
</section>

<!-- services: 2x2 photo cards, the strongest pattern in the set -->
<section class="band tint" id="services">
  <div class="wrap">
    <div class="center rv">
      <p class="eyebrow c">What We Do</p>
      <h2>Full-Service Yard Care Across {{area_name}}</h2>
      <p class="muted intro">Six services, one number to call, and a price agreed before the truck moves.</p>
    </div>
    <div class="cards">
      <a class="card rv" href="/lawn-care/mowing-edging/"><img src="/assets/img/mowing.jpg" alt="Mowing and edging a lawn" loading="lazy">
        <div class="card-t"><h3>Mowing and Edging</h3> <span class="arrow">{{i:arrow-right}}</span></div></a>
      <a class="card rv" href="/tree-care/tree-trimming/"><img src="/assets/img/tree-trimming.jpg" alt="Tree limbs trimmed back from a roofline" loading="lazy">
        <div class="card-t"><h3>Tree and Palm Trimming</h3> <span class="arrow">{{i:arrow-right}}</span></div></a>
      <a class="card rv" href="/mulch-and-beds/"><img src="/assets/img/mulch.jpg" alt="Fresh mulch laid in a garden bed" loading="lazy">
        <div class="card-t"><h3>Mulch and Flower Beds</h3> <span class="arrow">{{i:arrow-right}}</span></div></a>
      <a class="card rv" href="/cleanups/pressure-washing/"><img src="/assets/img/pressure-washing.jpg" alt="A driveway being pressure washed" loading="lazy">
        <div class="card-t"><h3>Pressure Washing</h3> <span class="arrow">{{i:arrow-right}}</span></div></a>
    </div>
    <div class="center more">
      <a class="btn btn-line" href="/lawn-care/">See Every Lawn Service {{i:arrow-right}}</a>
    </div>
  </div>
</section>

<!-- split 2: striped rows + two overlapping circles -->
<section class="band" id="cleanup">
  <div class="wrap split">
    <div class="rv">
      <h2>Reclaim the Weekend</h2>
      <p class="muted">Yard waste, storm debris, an old shed, the pile in the side yard that’s been there since you moved in. We load it by hand and it leaves with us the same visit, so nothing sits at the curb waiting on a pickup day.</p>
      <h3 class="h-gap">What We Haul</h3>
      <ul class="rows">
        <li><span class="dot"></span>Yard waste and storm debris</li>
        <li><span class="dot"></span>Old furniture and appliances</li>
        <li><span class="dot"></span>Garage and shed clear-outs</li>
        <li><span class="dot"></span>Fence and deck teardown</li>
        <li><span class="dot"></span>Post-renovation debris</li>
      </ul>
    </div>
    <div class="media rv">
      <div class="m-pair">
        <div class="a"><img src="/assets/img/junk-removal.jpg" alt="Yard waste loaded onto a trailer" loading="lazy"></div>
        <div class="b"><img src="/assets/img/edging.jpg" alt="A cleared and tidied yard" loading="lazy"></div>
      </div>
    </div>
  </div>
</section>

<!-- split 3: arch mask + check bullets + a stat card straddling the photo edge -->
<section class="band tint" id="beds">
  <div class="wrap split rev">
    <div class="media rv">
      <div class="m-arch"><img src="/assets/img/mulch.jpg" alt="A freshly mulched bed with a clean edge" loading="lazy"></div>
      <div class="float-card float-stat"><b>2-3 in.</b> <span>The mulch depth that actually holds weeds back.</span></div>
    </div>
    <div class="rv">
      <h2>Protect What You Planted</h2>
      <p class="muted">Beds are the cheapest part of a property to fix and the fastest to look neglected. A cut edge, the weeds out and fresh mulch at the right depth changes a front yard more than anything else for the money.</p>
      <ul class="checks">
        <li>{{i:check-circle}}<span><b>Cut the Edge First:</b> A defined bed line is what reads as maintained from the curb. Mulch on an undefined bed still looks untidy.</span></li>
        <li>{{i:check-circle}}<span><b>Weed, Then Mulch:</b> Mulching over live weeds buys a few weeks before they push straight back through.</span></li>
        <li>{{i:check-circle}}<span><b>Kept Off the Trunks:</b> Mulch piled against a trunk holds moisture on the bark, so we pull it back.</span></li>
      </ul>
      <a class="btn btn-accent" href="#quote">Book a Free Site Visit</a>
    </div>
  </div>
</section>

<section class="band" id="how">
  <div class="wrap">
    <div class="center rv">
      <p class="eyebrow c">The Process</p>
      <h2>How It Works</h2>
    </div>
    <ol class="steps">
      <li class="step rv"><p class="n">01</p> <h3>Send a Photo</h3> <p>Text a picture of the yard. You don’t need an appointment to get a number.</p></li>
      <li class="step rv"><p class="n">02</p> <h3>Get the Price</h3> <p>The quote comes back in the same thread, usually the same day.</p></li>
      <li class="step rv"><p class="n">03</p> <h3>We Do the Work</h3> <p>Cut, edged and blown down, with anything else we agreed cleared and hauled off.</p></li>
      <li class="step rv"><p class="n">04</p> <h3>Pay When It’s Done</h3> <p>{{payment}}</p></li>
    </ol>
  </div>
</section>

<section class="band tint" id="why">
  <div class="wrap">
    <div class="center rv">
      <p class="eyebrow c">Why {{short_name}}</p>
      <h2>The {{short_name}} Difference</h2>
    </div>
    <div class="feats">
      <div class="feat rv"><h3>A Number Before a Visit</h3> <p>Send a picture and the price comes back the same day. Nobody needs to walk your property to price a cut.</p></div>
      <div class="feat rv"><h3>One Invoice for Everything</h3> <p>The mow, the trees, the beds, the washing and the haul-off are one crew on one visit.</p></div>
      <div class="feat rv"><h3>A Crew That Cleans Up</h3> <p>Clippings, branches and the debris pile leave on the trailer, and we blow the hard surfaces clean before we go.</p></div>
    </div>
  </div>
</section>

<!--@estimate-->
<section class="band formband" id="quote">
  <div class="wrap formgrid">
    <div class="rv">
      <p class="eyebrow">Free Estimate</p>
      <h2>Get Your Free Yard Estimate</h2>
      <p class="lead">A photo and a street name is enough. You’ll get a real number back, usually the same day, with no obligation attached.</p>
      <p class="lead lead-strong">Or call <a href="tel:{{phone_e164}}">{{phone}}</a> and talk to someone now.</p>
    </div>
    <div class="rv">
      <form class="est" name="estimate" method="POST" action="/thanks/" data-netlify="true" netlify-honeypot="bot-field" enctype="multipart/form-data" id="quoteForm">
        <input type="hidden" name="form-name" value="estimate">
        <p class="hp"><label>Leave this empty <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
        <div class="f2">
          <div class="f-row"><label for="f-name">Name</label><input id="f-name" name="name" type="text" autocomplete="name" required></div>
          <div class="f-row"><label for="f-phone">Phone</label><input id="f-phone" name="phone" type="tel" autocomplete="tel" required></div>
        </div>
        <div class="f-row"><label for="f-addr">Street or Neighborhood</label><input id="f-addr" name="address" type="text" autocomplete="street-address" required></div>
        <div class="f-row"><label for="f-svc">What Do You Need</label>
          <select id="f-svc" name="service">
            <option>Mowing and edging</option><option>Tree or palm trimming</option>
            <option>Mulch and flower beds</option><option>Pressure washing</option>
            <option>Junk removal and haul-off</option><option>More than one of these</option>
          </select></div>
        <div class="f-row"><label for="f-msg">Anything Else</label><textarea id="f-msg" name="message" rows="3"></textarea></div>
        <div class="f-row"><label for="f-photo">Photo of the Yard</label><input id="f-photo" name="photo" type="file" accept="image/*"></div>
        <button class="btn btn-accent btn-block" type="submit">Request My Free Estimate</button>
        <p class="f-err" id="formErr" role="alert" hidden>That didn’t send. Call or text <a href="tel:{{phone_e164}}">{{phone}}</a> and we’ll take it from there.</p>
      </form>
      <div class="f-ok" id="formOk" tabindex="-1" hidden><b>Got it.</b> <p>Your details are in. If it’s urgent, call or text <a href="tel:{{phone_e164}}">{{phone}}</a>.</p></div>
    </div>
  </div>
</section>
<!--@/estimate-->

<section class="band tint" id="reviews" data-needs="reviews">
  <div class="wrap">
    <div class="center rv">
      <p class="eyebrow c">Reviews</p>
      <h2>What Customers Say</h2>
      <p class="muted intro">Word for word from our {{reviews_source}} profile.</p>
    </div>
    <div class="quotes">{{reviews_html}}</div>
    <div class="center more" data-needs="reviews_url">
      <a class="btn btn-line" href="{{reviews_url}}" target="_blank" rel="noopener">Read Every Review {{i:arrow-right}}</a>
    </div>
  </div>
</section>

<section class="band" id="areas">
  <div class="wrap center rv">
    <p class="eyebrow c">Service Area</p>
    <h2>Where We Work</h2>
    <p class="muted intro">Based in {{locality}} and out across {{area_name}} every week. If you’re near the edge of this list, it’s still worth asking.</p>
    <ul class="chips">{{areas_html}}</ul>
    <div class="more"><a class="btn btn-line" href="/service-areas/">See the Service Area Map {{i:arrow-right}}</a></div>
  </div>
</section>
<!--@/main-->
<!--@foot-->
<footer class="foot">
  <div class="wrap">
    <div class="fgrid">
      <div>
        <p class="flogo"><img src="/assets/icon-192.png" alt=""> <b>{{short_name}}</b></p>
        <p class="fblurb">Lawn care, tree work and cleanups across {{area_name}}. Text a photo of the yard and get the price back before anyone shows up.</p>
      </div>
      <div><h2>Services</h2> <ul>
        <li><a href="/lawn-care/mowing-edging/">Mowing and edging</a></li>
        <li><a href="/tree-care/tree-trimming/">Tree and palm trimming</a></li>
        <li><a href="/mulch-and-beds/">Mulch and flower beds</a></li>
        <li><a href="/cleanups/pressure-washing/">Pressure washing</a></li>
        <li><a href="/cleanups/junk-removal/">Junk removal</a></li></ul></div>
      <div><h2>Service Area</h2> <ul>
        {{areas_foot}}
        <li><a href="/service-areas/">Every area we cover</a></li></ul></div>
      <div><h2>Contact</h2> <ul>
        <li><a href="tel:{{phone_e164}}">{{phone}}</a></li>
        <li data-needs="texts_ok"><a href="sms:{{phone_e164}}">Text a photo</a></li>
        <li data-needs="email"><a href="mailto:{{email}}">{{email}}</a></li>
        <li data-needs="reviews_url"><a href="{{reviews_url}}" target="_blank" rel="noopener">Our {{reviews_source}} reviews</a></li>
        <li><a href="/contact/">Free estimate</a></li></ul></div>
    </div>
    <p class="disc" data-needs="disclaimer">{{disclaimer}}</p>
    <div class="fbar">
      <p>&copy; {{year}} {{name}}, {{locality}}, {{region}}</p>
      <p><a href="/privacy-policy/">Privacy</a> &middot; <a href="/terms/">Terms</a></p>
    </div>
  </div>
</footer>
<!--@/foot-->
<!--@actbar-->
<div class="actbar">
  <a class="btn btn-line" href="tel:{{phone_e164}}">{{i:phone}} Call</a>
  <a class="btn btn-accent" href="/contact/">Free Estimate</a>
</div>
<!--@/actbar-->
