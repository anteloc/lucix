# Regression with empty nested attributes in parameters

## Issue by user1 (2013-01-09)

Rails 3.2.11 is causing a regression when nested attributes have an empty value. For example, the following code works in 3.2.10 but throws an exception in 3.2.11:

``` javascript
            $.ajax('/home/index', {
                type: 'POST',
                contentType: "application/json; charset=utf-8",
                dataType: "json",
                data: JSON.stringify({ post: { comments_attributes: [] }}),
                error: function(response, status, jqxhr) { $("#response").html(response.responseText); },
                success: function(response, status, jqxhr) { $("#response").html("Request successful"); }
            });
        });
```

You can reproduce the bug with the following repro application:
- Clone: https://github.com/Chetane/rails-3.2.11-nested-attributes-bug
- Rake db:migrate, rails server
- Go to home/index controller and follow steps

This is breaking my application, and other will most likely encounter this exception. This commit is causing the regression: https://github.com/rails/rails/commit/d5cd97baa44fa66dc681041a213092b45c57c32 

``` ruby
hash[k] = nil if v.empty
```

## Comment 1 by user2 (2013-01-09)

+1

We had to work around this in production just after we deployed 3.2.11. An empty array is a perfectly reasonable value.

## Comment 2 by user3 (2013-01-09)

+1

I don't usually comment on issues, but I'm sorry, this is pretty upsetting. An empty array and nil are not the same thing at all.

## Comment 3 by user4 (2013-01-09)

+1

Why is the fix in JSON parsing instead of in query generation?

Note that this fix also strips nils from within arrays (eg. [1, 2, 3, nil] => [1, 2, 3])

## Comment 4 by user5 (2013-01-09)

Should be related to #8831

## Comment 5 by user1 (2013-01-09)

Definitely related. It's worth pointing however that in this case, an exception is thrown. In #8831, it silently strips nil. Both should definitely be fixed.

## Comment 6 by user6 (2013-01-09)

Please do investigate! Need a fix that doesn't result in args injection. See the tests @ https://github.com/rails/rails/commit/d5cd97baa44fa66dc681041a213092b45c57c32#L7R27

## Comment 7 by user7 (2013-01-09)

tough question: leave nils and expect injection in find methods or remove them and get JSON broken. I don't know..

## Comment 8 by user8 (2013-01-09)

+1

## Comment 9 by user9 (2013-01-09)

+1.
My app is broken because of this patch. And this application does not even use ActiveRecord.

## Comment 10 by user7 (2013-01-09)

ok, +1 too

## Comment 11 by user10 (2013-01-09)

+1

## Comment 12 by user6 (2013-01-09)

We have +7 but no code proposed. Please do investigate!

## Comment 13 by user11 (2013-01-09)

+1

## Comment 14 by user12 (2013-01-09)

+1 on this issue.  Perhaps the solution is to **delete the key** from the params hash rather than setting the value to nil  (which is my current work-around in a before_filter ). 

## Comment 15 by user13 (2013-01-09)

+1

## Comment 16 by user14 (2013-01-09)

+1

## Comment 17 by user13 (2013-01-09)

After investigating it some more, I totally understand why this was implemented the way it was implemented. Rails needs to be secure by default.

Maybe we should add a `params_from_post_data` method that would still let people get around this. Thoughts?

I am investigating if this would work in my own applications. If it works and people feel like it is a good work around I'll submit a patch. 

## Comment 18 by user13 (2013-01-09)

Params from post data would look kinda like this:

```
  def json_params
    @json_params ||= ActionController::Parameters.new(ActiveSupport::JSON.decode(request.body))
  end
```

But would need to handle XML, JSON, etc. Thoughts?

## Comment 19 by user2 (2013-01-09)

@TheJeff : I'm not sure why empty JSON arrays are a security problem in ActionPack.

They may be a problem for AR, but but that's AR's problem, not ActionPack's.

## Comment 20 by user13 (2013-01-09)

Oh, ActionController::Parameters.new is part of StrongParameters & Rails4, not in Rails 3. 

## Comment 21 by user13 (2013-01-09)

@user2 I agree, but don't see a way to fix this issue without severely crippling ActiveRecord (basically disallowing searching for nil values).

Personally, I feel like this is a per-application security vulnerability, but at the same time I respect the Rails Cores team working to make Rails secure by default. 

Another way to fix this would be to extend StrongParameters so that a require or allow would make sure that that value is not an Array or Hash, but that would require people to move to StrongParameters. 

## Comment 22 by user2 (2013-01-09)

Requiring people to use StrongParameters in Rails 4 would be an acceptable resolution to this bug.

But mutilating data that comes in to cover the persistence layer's weaknesses is ridiculous. I'm assuming this bug was an oversight.

## Comment 23 by user15 (2013-01-09)

+1 This will likely break things for us as well.

## Comment 24 by user13 (2013-01-09)

@user2 I believe it was an oversight, but also I don't really know of any other way to solve this issue without doing it. I am racking my brain for a solution and I just can't think of another one. 

## Comment 25 by user16 (2013-01-09)

We've created a before filter that will fix this issue until there is a new actionpack release see the gist here:

https://gist.github.com/4495772

## Comment 26 by user17 (2013-01-09)

+1

## Comment 27 by user18 (2013-01-09)

+1

## Comment 28 by user19 (2013-01-09)

+1

## Comment 29 by user20 (2013-01-09)

+1

## Comment 30 by user21 (2013-01-09)

+1 seeing a lot of "undefined method `length' for nil:NilClass"...

## Comment 31 by user22 (2013-01-10)

Hi, here's my attempt at a fix: #8862

## Comment 32 by user23 (2013-01-10)

+1

## Comment 33 by user24 (2013-01-10)

+1 – please fix the fix!

## Comment 34 by user8 (2013-01-10)

https://github.com/rapid7/metasploit-framework/pull/1281

A metasploit has been released to drop the attacker to a shell on vulnerable server. 

We are currently unable to update to 3.2.11 because the regression breaks things.

Is there anything we can do in the meantime to mitigate the risk without updating? 

## Comment 35 by user22 (2013-01-10)

@brightbits, if you don't use XML, add a file at `config/initializers/cve_2013_0156_patch.rb`, containing:

``` ruby
# Workaround for security vulnerability in https://groups.google.com/forum/#!topic/rubyonrails-security/61bkgvnSGTQ/discussion
ActionDispatch::ParamsParser::DEFAULT_PARSERS.delete(Mime::XML)
```

## Comment 36 by user1 (2013-01-10)

See https://groups.google.com/forum/m/?fromgroups#!topic/rubyonrails-security/61bkgvnSGTQ for workarounds. 

## Comment 37 by user25 (2013-01-10)

For everyone that have this problem - you can revert to old method with this: https://gist.github.com/e01089009479a1596056

BTW - it's sad that someone is messing all JSON-based applications just because there is small probability to corrupt something by searching nil in database. That's wrong solution to this problem and it should be reverted immediately.

## Comment 38 by user26 (2013-01-10)

How about `params` becomes a cleaned version that only contains `String`, `Array` and `Hash`, and `params.body` is the un-tampered-with data from the request body.

## Comment 39 by user9 (2013-01-10)

@user25 : I totally agree with you. This is not the job of ActionPack to strip params from the user input just because it may lead to a leak in ActiveRecord.
I'm suffering from this regression and not even using AR at all in my latest applications.

## Comment 40 by user25 (2013-01-10)

@slainer68 did you tried my fix? I'm also not using AR and that fixed it.

Another thing is that releasing something like this together with critical path(second one is really critical) is stupid and surely will prevent a lot of people from updating :/

## Comment 41 by user8 (2013-01-10)

@user25 Your fix works but I've had to change it slightly: https://gist.github.com/4501559

This didn't fix everything for us as we use serialize :something, JSON which has the same problem!

Many thanks

## Comment 42 by user25 (2013-01-10)

@brightbits fixed my gist and tweaked a little. I'm pretty sure that serialize bug is not reported(this is related, but it's separate one) - please report and write test case.

## Comment 43 by user8 (2013-01-10)

@user25 

I'd remove the indentation with this

``` ruby
return unless request.format.json? 
```

We are currently investigating the serialize case, to work out the cause. A issue will be opened when we have more information

## Comment 44 by user25 (2013-01-10)

@brightbits that's correct. Still it's bypassing bug instead of fixing it. I just created pull request #8870 with revert of this functionality - that's probably only reasonable fix for this.

## Comment 45 by user27 (2013-01-10)

+1

## Comment 46 by user15 (2013-01-10)

We're using the following work-around for this issue:
- Keep initializer disabling XML parameter parsing from hotfixes linked above
- Patch the ParamsParser middleware to remove the usage of `deep_munge()` from stripping empty parameters

This isn't ideal, but seemed like the best compromise to allow us to upgrade to 3.2.11 and take all of the other fixes (currently on 3.2.8)

## Comment 47 by user28 (2013-01-11)

+1.

Thanks for the hard work everyone. It's a tricky one to solve!

## Comment 48 by user6 (2013-01-11)

Secure by default! Pending a fix that helps prevent unintentional args injection, you can workaround in Rails 3.x by swapping out the default ParamsParser middleware with your own:

``` ruby
config.middleware.swap ActionDispatch::ParamsParser,
  ActionDispatch::ParamsParser,
  Mime::JSON => lambda { |body| Yajl.load(body).with_indifferent_access }
```

## Comment 49 by user29 (2013-01-11)

The previous workaround by @user6 worked like a charm. Thanks! In fact, I learned that since 2.3.6 Rails [uses yajl for json decoding if you require yajl-ruby](http://weblog.rubyonrails.org/2010/5/22/ruby-on-rails-2-3-6-released/).

## Comment 50 by user30 (2013-01-11)

@user6 so where is this ParamsParser middleware file located please?

## Comment 51 by user31 (2013-01-11)

+1 on rails 3.1.10 

Workaround from https://github.com/rails/rails/pull/8862#issuecomment-12104792 worked as a temp fix.

## Comment 52 by user32 (2013-01-11)

+1 on 3.0.19

## Comment 53 by user33 (2013-01-11)

+1

## Comment 54 by user34 (2013-01-11)

This is already fixed

## Comment 55 by user34 (2013-01-11)

And please before posting useless +1 comments, at least read the issue

## Comment 56 by user34 (2013-01-11)

oops, pull request was not merged yet. Sorry

## Comment 57 by user35 (2013-01-14)

+1 on reverting this back once the main security issue is solved.

## Comment 58 by user36 (2013-01-14)

@user34 which pull request that you speaks of? Curious because want to review it.

## Comment 59 by user34 (2013-01-14)

It is linked on this issue.

## Comment 60 by user36 (2013-01-14)

@user34 there are many pull requests linked to this ticket. I am truly sorry, but I can't quite figure out, which one is being considered for being merged. 

## Comment 61 by user25 (2013-01-14)

@user36 there are only two pull requests linked to this issue - #8862 and #8870, out of which only one is open.

## Comment 62 by user34 (2013-01-14)

@user36 sorry I was away from computer so I could not link the pull request. I was talking about #8862

## Comment 63 by user25 (2013-01-14)

@user34 is there any possibility that Rails will start parsing JSON in correct way? Because #8862 is surely not fixing it. Something like optional switch `dont_spoil_my_json`?

## Comment 64 by user37 (2013-01-15)

FYI: [monkey-patch](https://gist.github.com/4534716) for rails 2.3 and 3.0 

## Comment 65 by user38 (2013-01-15)

:+1: 

## Comment 66 by user39 (2013-01-17)

Any updates to this issue?  It's still holding us up from updating.  I wish I understood what was going on and could offer more help then being a pest!  :+1: 

## Comment 67 by user37 (2013-01-17)

It should be safer to just update and disable deep munge for now then not
update
On Jan 16, 2013 11:28 PM, "Altonymous" notifications@github.com wrote:

> Any updates to this issue? It's still holding us up from updating. I wish
> I understood what was going on and could offer more help then being a pest! [image:
> :+1:]
> 
> —
> Reply to this email directly or view it on GitHubhttps://github.com/rails/rails/issues/8832#issuecomment-12357297.

## Comment 68 by user24 (2013-01-18)

Apps have been securely broken for a week and a half. Hmm.

## Comment 69 by user40 (2013-01-25)

[arel](https://github.com/rails/arel/) seems to already have this fixed (as of last summer) in how query generation works. 
- https://github.com/rails/arel/commit/cbff1bcf385aba876933b2b4569826e9bc46183c
- https://github.com/rails/arel/commit/62207faee92c820da9fbc9cc6fe785461c2d826b

These are not released yet (they only seem to be in master). It seems that the change mentioned in this commit that is problematic can be removed if these changes make it out into a release.

## Comment 70 by user40 (2013-01-25)

Note: the above only deals with truly empty hashes or arrays and not arrays containing nil values.

## Comment 71 by user40 (2013-01-25)

With regard to arrays containing nil values this is a strange fix at the framework level since since querying for nil in a collection is entirely valid (or invalid) depending on the context. It depends on what the application is doing. 

I :heart: that the workarounds for this is to completely ignore the fix that CVE-2012-0155 was supposed to supply.

If Rails keeps in this _security_ fix to be _secure-by-default_ then it seems it should at least be able to be turned off on a per controller/action/route basis and should be moved into StrongParameters. That would allow the application developer to make the call on an action-level and give people who currently have broken apps, can't upgrade because it breaks things, or don't want to undo the suggested _security fix_, globally for their app (which is the most ironic thing for the recommendation post-security-fix be to undo the security-fix.

I'd be happy to work on a patch if any one else can confirm this is a worthwhile line of thought to pursue. If it's not then there's no need wasting time.

## Comment 72 by user40 (2013-01-25)

According to @dhh on https://github.com/rails/strong_parameters/issues/82 @fxn is already working on the above described feature in StrongParameters.

## Comment 73 by user40 (2013-01-29)

@manlycode has a PR ( https://github.com/rails/rails/pull/9117 ) which will resolve unnecessary failures by ensuring that nils are treated the same as [] and {} previously.

## Comment 74 by user41 (2013-03-03)

Is this is still an issue in the rails gem out on rubygems, 3.2.13.rc1? I'm concerned about breaking my app by upgrading.

## Comment 75 by user42 (2013-03-05)

@tenderlove's commit above doesn't solve the issue of the surprise introduced by an array parameter being changed to `nil`. [This](https://github.com/rails/rails/pull/9569) might.

## Comment 76 by user43 (2013-03-05)

_One day at Rails world headquarters…_

**DHH**: All these damn kids are using these snazzy front-end app frameworks. How can we compete?

**DEV**: What if we mangle all JSON input so whole subsets of the JSON language can no longer be expressed by a front-end client when talking to a Rails server?

**DHH**: _Genius_. We'll backdoor it the next time we have a massive security hole and everyone is eager to upgrade.

## Comment 77 by user44 (2013-03-10)

3.2.13.rc2 doesn't fix it either

## Comment 78 by user45 (2013-03-14)

:+1: 

## Comment 79 by user46 (2013-03-14)

I'm using 3.2.12 and this isn't fixed yet!

## Comment 80 by user44 (2013-03-18)

Not a big surprise, but it's also not fixed in the new 3.2.13 release.

## Comment 81 by user34 (2013-03-18)

Please do investigate. It is not fixed yet because no one come with a solution for it that doesn't introduce security holes.

## Comment 82 by user42 (2013-03-18)

@user34 I think I did. https://github.com/rails/rails/pull/9569

## Comment 83 by user13 (2013-03-18)

@user34 What about #8862 ?

## Comment 84 by user34 (2013-03-18)

I'll ask to our security team to review these pull requests. Thank you guys

## Comment 85 by user25 (2013-03-18)

Difference between #9569 and #8862:

Received JSON:

``` json
{"person":[null]}
```

Result in #9569:

``` ruby
{"person":[]}
```

Result in #8862:

``` ruby
{"person":nil}
```

First result is probably more acceptable(it preserves class of array no matter what) while second is breaking JSON even further(empty array => array, array with nil => nil). This still is not valid parsing of JSON, but at least it will not break so many APIs...

## Comment 86 by user22 (2013-03-18)

#8862 https://github.com/rails/rails/issues/8862 preserves the current
behaviour, since [null] is currently parsed as nil. It just adds a case so
that [] is parsed as [].

On Tue, Mar 19, 2013 at 8:26 AM, Bernard Potocki
notifications@github.comwrote:

> Difference between #9569 https://github.com/rails/rails/issues/9569 and
> #8862 https://github.com/rails/rails/issues/8862:
> 
> Received JSON:
> 
> {"person":[null]}
> 
> Result in #9569 https://github.com/rails/rails/issues/9569:
> 
> {"person":[]}
> 
> Result in #8862 https://github.com/rails/rails/issues/8862:
> 
> {"person":nil}
> 
> First result is probably more acceptable(it preserves class of array no
> matter what) while second is breaking JSON even further(empty array =>
> array, array with nil => nil). This still is not valid parsing of JSON, but
> at least it will not break so many APIs...
> 
> —
> Reply to this email directly or view it on GitHubhttps://github.com/rails/rails/issues/8832#issuecomment-15076137
> .

## Comment 87 by user25 (2013-03-18)

Yes - that's exactly what I'm calling breaking it even further, as it increase inconsistency. Current behavior is totally breaking JSON applications, but at least is consistent. #9569 is not perfect, but much better than current behavior and #8862.

## Comment 88 by user47 (2013-03-19)

+1 - caught this in the wild with v3.2.13

## Comment 89 by user48 (2013-03-19)

+1

## Comment 90 by user49 (2013-03-20)

:(

## Comment 91 by user13 (2013-04-03)

@user34 any update on any of these pull requests?

## Comment 92 by user50 (2013-04-12)

+1 This is causing us headaches developing a JSON api.  There's no way that passing in { "some_array" : [] } should be recieved as { :some_array => nil }

## Comment 93 by user7 (2013-04-13)

we should rather replace nils with ''

## Comment 94 by user51 (2013-04-17)

+1

## Comment 95 by user52 (2013-04-17)

+1

## Comment 96 by user53 (2013-04-29)

Need it too.

## Comment 97 by user54 (2013-05-18)

+1

## Comment 98 by user55 (2013-06-21)

+1

## Comment 99 by user56 (2013-07-03)

+1

## Comment 100 by user57 (2013-07-04)

+1

## Comment 101 by user58 (2013-09-04)

Was this resolved in 3.2.14? I don't see anything in the Changelogs.

## Comment 102 by user59 (2013-09-04)

@user58 as you can see, the issue is still open.

## Comment 103 by user41 (2013-09-04)

@user59 Do you know if this issue exists in Rails 4? We haven't upgraded to Rails 4 yet and I'm concerned that it'll break our JSON API if this problem still exists in Rails 4.

## Comment 104 by user59 (2013-09-04)

I don't remember off the top of my head if this issue ever affected 4 or not, I think so?

## Comment 105 by user41 (2013-09-04)

Hm. What are other people on this thread doing to work around it? Is everyone just accepting this badness? We have tons of AJAX calls in our web app that post arrays, which can be empty `[]` -- when I had tried upgrading 8 months ago, lots of our controller actions broke for things such as NoMethodError :each on nil. We're still on 3.2.10 using the workaround described in https://groups.google.com/forum/m/?fromgroups#!topic/rubyonrails-security/61bkgvnSGTQ. We could live with the upgrade by always doing something like `params[:my_array] || []` but that's suboptimal.

## Comment 106 by user12 (2013-09-04)

As mentioned above, I'm deleting the key

``` ruby
  before_filter :fix_params

  # my fix for https://github.com/rails/rails/issues/8832
  def fix_params
    if params and params['list'] and params['list'].key?('items_attributes') and 
            params['list']['items_attributes'].nil?
      params['list'].delete('items_attributes')
    end
  end
```

## Comment 107 by user60 (2013-09-11)

@user41 Yeah, I just ran into it in Rails 4.0.0.

## Comment 108 by user13 (2013-09-11)

@user34 @tenderlove Any way to get some love on this issue? 

## Comment 109 by user61 (2013-09-26)

Ouch, this is still open? :)

## Comment 110 by user62 (2013-10-08)

+1

## Comment 111 by user55 (2013-10-24)

+1

## Comment 112 by user63 (2013-10-28)

+1, Rails 4.0.0

## Comment 113 by user64 (2013-10-31)

+1. We need to be able to distinguish between "no value given" and "empty array," esp. as code rarely assumes anything unique about empty arrays.

## Comment 114 by user65 (2013-11-01)

By "no value given" I assume you mean nil? If so, here's one potential distinction:

arr = [] # Empty array
arr[0] # Element 0 returns nil

n = nil # No value given
n[0] # => Element 0 returns an error: NoMethodError: undefined method `[]' for nil:NilClass

## Comment 115 by user65 (2013-11-03)

Is this fixed in Rails 4.0.1?

## Comment 116 by user66 (2013-11-09)

Still seeing the issue with 4.0.1

## Comment 117 by user42 (2013-11-09)

Milestone is set to `4.0.2`.

## Comment 118 by user34 (2013-11-09)

But this doesn't mean it will be included in 4.0.2 :smile:

## Comment 119 by user67 (2013-11-11)

+1

## Comment 120 by user68 (2013-11-11)

+1 Still an issue for me.  I need a JSON `[]` to not be changed to `nil` behind my back for my JSON API to work.

## Comment 121 by user25 (2013-11-11)

I would opt for removal of [this](https://github.com/rails/rails/blob/master/actionpack/lib/action_dispatch/request/utils.rb) - it's no longer necessary after permitted params were introduced.

## Comment 122 by user69 (2013-11-13)

Looks like #11044 should solve this.

## Comment 123 by user43 (2013-11-13)

LOL @ milestone 4.0.2.

"Hey guys, remember that time we broke compliance with JSON in a patch release? Well we're going to fix it in a patch release, too. Hope you didn't write any hacks to get around the asinine behavior."

## Comment 124 by user34 (2013-11-13)

Like I said, the milestone doesn't mean it will be fixed on that milestone,
it is just to make sure we will revisit this issue when release that
milestone.
On Nov 13, 2013 8:52 PM, "Jason Petersen" notifications@github.com wrote:

> LOL @ milestone 4.0.2.
> 
> "Hey guys, remember that time we broke compliance with JSON in a patch
> release? Well we're going to fix it in a patch release, too. Hope you
> didn't write any hacks to get around the asinine behavior."
> 
> —
> Reply to this email directly or view it on GitHubhttps://github.com/rails/rails/issues/8832#issuecomment-28442476
> .

## Comment 125 by user43 (2013-11-14)

Ah. Serves me right to open my mouth before reading all the comments (though in all honestly I'm squelching this thread now because it's just been :+1:s for months now).

## Comment 126 by user1 (2013-11-14)

Can a contributor add the "Regression" label to this issue please? 

## Comment 127 by user34 (2013-11-14)

Agree with you we have to take a decision here. This is why I added the
milestone. I'll make sure we come with some solution before the 4.0.2
release. But it can be included only on 4.1.
On Nov 13, 2013 10:47 PM, "Jason Petersen" notifications@github.com wrote:

> Ah. Serves me right to open my mouth before reading all the comments
> (though in all honestly I'm squelching this thread now because it's just
> been [image: :+1:]s for months now).
> 
> —
> Reply to this email directly or view it on GitHubhttps://github.com/rails/rails/issues/8832#issuecomment-28450070
> .

## Comment 128 by user25 (2013-11-14)

@user34 what is the reason for deep munge after implementation of permitted params. From what I remember the reason was passing array instead of string, which is now prevented by default...

## Comment 129 by user70 (2013-12-11)

+1

## Comment 130 by user55 (2013-12-12)

+1

## Comment 131 by user71 (2013-12-13)

:+1:

## Comment 132 by user72 (2013-12-15)

+1

## Comment 133 by user73 (2013-12-17)

+1

## Comment 134 by user74 (2013-12-20)

Hey guys, thank you for submitting this and expressing your concerns about this issue! Speaking for myself, I understand where you are coming from, and I agree we could do better. Unfortunately, this PR does not meet our requirements for an acceptable solution to the problem.

**Please stop responding with +1s and "me too"s.** Those comments are only going to create noise for everyone and slow down the progress. **We heard you loud and clear, and yes, we definitely care a lot about your opinion on this.**

Instead, please head over to #13420 for the background and contribute your ideas. Thanks again!  :heart: :green_heart: :blue_heart: :yellow_heart: :purple_heart: