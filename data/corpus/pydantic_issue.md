# No module named 'pydantic_core._pydantic_core' using AWS Lambdas

## Issue by user1 (2023-07-10)

**Initial Checks**

- [X] I confirm that I'm using Pydantic V2 installed directly from the `main` branch, or equivalent

**Description**

I have pydantic 2.0.2 installed into my AWS Lambda with python3.10 and whenever I try to import pydantic I get the following exception:
```
[ERROR] Runtime.ImportModuleError: Unable to import module 'app': No module named 'pydantic_core._pydantic_core'
Traceback (most recent call last):
```

I already checked that the module exists and it is accessible from python path. It was working with pydantic v1.

**Example Code**

_No response_

**Python, Pydantic & OS Version**

```Text
I can't import pydantic but the directory shows:

pydantic-2.0.2.dist-info
pydantic_core-2.1.2.dist-info
```


Selected Assignee: @user4

## Comment 1 by user2 (2023-07-10)

I'm seeing this as well with `fastapi-0.100.0`, `pydantic-2.0.2`, and `pydantic-core-2.1.2`:
```
File "/var/task/fastapi/params.py", line 5, in <module>
from pydantic.fields import FieldInfo
File "/var/task/pydantic/__init__.py", line 3, in <module>
import pydantic_core
File "/var/task/pydantic_core/__init__.py", line 6, in <module>
from ._pydantic_core import (
ModuleNotFoundError: No module named 'pydantic_core._pydantic_core'
```

## Comment 2 by user3 (2023-07-10)

I asked about this on twitter and people said it was working fine for them - https://twitter.com/pydantic/status/1678298418983124992.

## Comment 3 by user3 (2023-07-10)

Weird that pydantic is being installed from the sdist, not the wheel. If you don't have the rust toolchain available to build pydantic-core, and you're not installing a wheel, it makes sense that you can't import `pydantic_core._pydantic_core` - that's the binary shared library.

Maybe it's related to which architecture you're using? Could you give more information about how the lambda function is being 
called?

## Comment 4 by user2 (2023-07-10)

It's also quite odd that fastapi (0.100.0)'s requirements are `"pydantic>=1.7.4,!=1.8,!=1.8.1,!=2.0.0,!=2.0.1,<3.0.0",`....

## Comment 5 by user3 (2023-07-10)

not really, they're trying to support as many versions of pydantic as possible - FastAPI 0.100 has support for both Pydantic V1 and Pydantic V2 - @tiangolo did an amazing job with this, so you can upgrade fastapi without having to upgrade pydantic yet.

## Comment 6 by user1 (2023-07-10)

> Maybe it's related to which architecture you're using? Could you give more information about how the lambda function is being called?

Forgot to mention the Lambda is running in arm64, the pydantic library was installed using a docker running the official python3.10 arm64 image. I'm calling the lambda function directly from the AWS console using a test event

## Comment 7 by user2 (2023-07-10)

I'm on x86_64/amd64.  My lambda isn't using pydantic directly if that helps.

## Comment 8 by user3 (2023-07-10)

Can you show the log from building/installing python packages.

## Comment 9 by user1 (2023-07-10)

Sure, I'm using CDK to build the lambda function
```
Collecting redis==4.5.5
  Downloading redis-4.5.5-py3-none-any.whl (240 kB)
     ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 240.3/240.3 kB 17.4 MB/s eta 0:00:00
Collecting pydantic==2.0.2
  Downloading pydantic-2.0.2-py3-none-any.whl (359 kB)
     ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 359.1/359.1 kB 249.1 MB/s eta 0:00:00
Collecting async-timeout>=4.0.2
  Downloading async_timeout-4.0.2-py3-none-any.whl (5.8 kB)
Collecting pydantic-core==2.1.2
  Downloading pydantic_core-2.1.2-cp310-cp310-manylinux_2_17_x86_64.manylinux2014_x86_64.whl (1.8 MB)
     ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 1.8/1.8 MB 5.7 MB/s eta 0:00:00
Collecting annotated-types>=0.4.0
  Downloading annotated_types-0.5.0-py3-none-any.whl (11 kB)
Collecting typing-extensions>=4.6.1
  Downloading typing_extensions-4.7.1-py3-none-any.whl (33 kB)
Installing collected packages: typing-extensions, async-timeout, annotated-types, redis, pydantic-core, pydantic
Successfully installed annotated-types-0.5.0 async-timeout-4.0.2 pydantic-2.0.2 pydantic-core-2.1.2 redis-4.5.5 typing-extensions-4.7.1
WARNING: Running pip as the 'root' user can result in broken permissions and conflicting behaviour with the system package manager. It is recommended to use a virtual environment instead: https://pip.pypa.io/warnings/venv
[notice] A new release of pip is available: 23.0.1 -> 23.1.2
[notice] To update, run: pip install --upgrade pip
```

## Comment 10 by user3 (2023-07-10)

Well there's you're issue - you're installing the `x86_64` wheel but trying to run it on `amd64`.

I've no idea what CDK is, but it/they most have instructions on how to "cross install" binary packages.

Try asking on their GitHub. You might also try Googling how they cope with other binary packages like cryptography, pillow, bcrypt etc.

## Comment 11 by user1 (2023-07-10)

Oh wow, that's right. Thanks for your help

## Comment 12 by user4 (2023-07-10)

There may be overlapping issues here, @user2 is reporting "`x86_64/amd64`" (which afaik are the same thing) and @user1 is reporting `arm64`.

## Comment 13 by user2 (2023-07-10)

Yes, I'm definitely not using cross-built binaries, and it seems to be getting an appropriate binary for the AWS lambda `python3.8` runtime:
```
Collecting fastapi>=0.42.0
   Downloading fastapi-0.100.0-py3-none-any.whl (65 kB)
Collecting pydantic!=1.8,!=1.8.1,!=2.0.0,!=2.0.1,<3.0.0,>=1.7.4
   Downloading pydantic-2.0.2-py3-none-any.whl (359 kB)
Collecting pydantic-core==2.1.2
   Downloading pydantic_core-2.1.2-cp37-cp37m-manylinux_2_17_x86_64.manylinux2014_x86_64.whl (1.8 MB)
```

## Comment 14 by user5 (2023-07-11)

@user2 it seems the pydantic-core wheel is specifically for python 3.7 (cp37), while you said you are running python 3.8

## Comment 15 by user4 (2023-07-11)

We do ship wheels for all python versions, possibly a mismatch between environment during build and runtime?

## Comment 16 by user2 (2023-07-11)

> @user2 it seems the pydantic-core wheel is specifically for python 3.7 (cp37), while you said you are running python 3.8

Yep, that is it.  I'll update the build environment to match versions.  Thanks for your help!

## Comment 17 by user6 (2023-07-13)

I encountered a similar problem this week, and I found that changing the runtime from Python 3.9 to Python 3.10 resolved it. I have attached a screenshot of the AWS runtime settings below for your reference.

![Screenshot 2023-07-13 at 08 30 34](https://github.com/pydantic/pydantic/assets/19341315/7f623e76-cfbd-44c3-8456-4b4d8d927b5d)

## Comment 18 by user7 (2023-07-18)

@user1 I have the same issue. I use the official AWS lambda arm64 python 3.10 image to assemble the dependencies with platform set to arm64. 

<img width="1520" alt="Screenshot 2023-07-18 at 22 02 39" src="https://github.com/pydantic/pydantic/assets/4339588/6ba5fecc-0f9c-406b-86cd-ea3e77fe2151">

`
Collecting pydantic-core==2.3.0 (from pydantic!=1.8,!=1.8.1,!=2.0.0,!=2.0.1,<3.0.0,>=1.7.4->fastapi>=0.100.0->-r /tmp/requirements.txt (line 2))
  Obtaining dependency information for pydantic-core==2.3.0 from https://files.pythonhosted.org/packages/2d/1e/d7ef26e565273dd26c0309244f43c0ec555ed4ba9ef83d794967b432c4c9/pydantic_core-2.3.0-cp310-cp310-manylinux_2_17_x86_64.manylinux2014_x86_64.whl.metadata
  Downloading pydantic_core-2.3.0-cp310-cp310-manylinux_2_17_x86_64.manylinux2014_x86_64.whl.metadata (5.1 kB)
`

What did you do change from arm64 runtime to x86_64? I would like to stay on ARM though :-)


## Comment 19 by user4 (2023-07-18)

@user7 how are you building your lambda? You should be able to install the arm wheel instead of the x86_64 one.

## Comment 20 by user7 (2023-07-18)

@user4 I create my docker image:

```
FROM --platform=linux/arm64 amazon/aws-lambda-python:3.10

ARG github_token
ENV GITHUB_TOKEN=$github_token

COPY requirements.txt /tmp

RUN python -m pip install --upgrade pip
```

And run the dependencies install:
```
docker build --platform=linux/arm64 --build-arg var_name=${VARIABLE_NAME} -t armlinuxpy310 .
docker run -itd --name deps_builder -v $(shell pwd)/layers:/tmp/deps -e GITHUB_TOKEN armlinuxpy310 /bin/sh
docker exec deps_builder python -m pip install -t /tmp/deps/python -r /tmp/requirements.txt
```

The output from the container however displays the x86_64 versions of pydantic core has been pulled.



## Comment 21 by user4 (2023-07-19)

According to the [docker image registry](https://hub.docker.com/layers/amazon/aws-lambda-python/3.10/images/sha256-3914f5a0e3788a851feabbe9ba2c304ec9fd981fcd2d955644fa853634baa69d?context=explore) your base image is an x86_64 (amd64) image:

![image](https://github.com/pydantic/pydantic/assets/1939362/3493df10-2d07-4a2d-a71a-dbc672d82b9f)

I'm not entirely sure how your image is working (emulation?) though I suspect that the python inside is identifying itself as x86_64, hence the wrong wheels getting pulled. It looks like `FROM --platform=linux/arm64` doesn't error if the image isn't multiplatform, which is unfortunate.

Can you retry with `public.ecr.aws/lambda/python:3.10` as your base image instead? That is a proper multiplatform manifest:

```
david@david-pc:~$ docker buildx imagetools inspect amazon/aws-lambda-python:3.10
Name:      docker.io/amazon/aws-lambda-python:3.10
MediaType: application/vnd.docker.distribution.manifest.v2+json
Digest:    sha256:3914f5a0e3788a851feabbe9ba2c304ec9fd981fcd2d955644fa853634baa69d

----

david@david-pc:~$ docker buildx imagetools inspect public.ecr.aws/lambda/python:3.10
Name:      public.ecr.aws/lambda/python:3.10
MediaType: application/vnd.docker.distribution.manifest.list.v2+json
Digest:    sha256:c12570172ee77c2f5f21e776cfa8f42b01d428ea64e2fb80b4bc47aecff34fd6

Manifests:
  Name:      public.ecr.aws/lambda/python:3.10@sha256:b776f3d5894f7fe5daa82fea7850b085299d35d2a17a705c5067c64bdf9565d4
  MediaType: application/vnd.docker.distribution.manifest.v2+json
  Platform:  linux/arm64/v8

  Name:      public.ecr.aws/lambda/python:3.10@sha256:3914f5a0e3788a851feabbe9ba2c304ec9fd981fcd2d955644fa853634baa69d
  MediaType: application/vnd.docker.distribution.manifest.v2+json
  Platform:  linux/amd64
```

## Comment 22 by user7 (2023-07-19)

Hello @user4 thanks for your answer, I just came here to tell you I figured it out to avoid you spending time on this. You are correct with the docker image. To really make sure:

```
FROM --platform=linux/arm64 public.ecr.aws/lambda/python:3.10-arm64
```

On top of that I realised that docker was raising a warning on the architecture mismatch when not adding the platform option:

```
docker run --platform=linux/arm64 -itd --name deps_builder -v $(shell pwd)/layers:/tmp/deps -e GITHUB_TOKEN armlinuxpy310 /bin/sh
```

With the both above I was sure to be on an emulated arm64 environment and I pulled the correct pydantic packages.

## Comment 23 by user8 (2023-07-20)

@user4 I got this error with `fastapi==0.100.0` and Python 3.8 on AWS lambda. I confirm it's using x86_64 architecture, and if I switch back to `fastapi==0.99.1` then I don't get the error. Any suggestions on how to fix this?

## Comment 24 by user4 (2023-07-20)

@25thbamofthetower can you share detail about how you are building your lambda?

## Comment 25 by user9 (2023-07-21)

> @25thbamofthetower can you share detail about how you are building your lambda?

We have two generations of amplify apps.

One app is pushed manually with `amplify push` on the developer laptop. `amplify push` will build a lambda and deploy it to AWS. It uses several config files. One of them is cloudformation-template.json file.

The newer generation will build and deploy the app, including the lambda, automatically on commits to a specific git branch, e.g. main. 

Here is more information: https://docs.amplify.aws/cli/function/#function-templates

This is the relevant section of it of the cloudformation template json:

```
  "Resources": {
    "LambdaFunction": {
      "Type": "AWS::Lambda::Function",
      "Metadata": {
        "aws:asset:path": "./src",
        "aws:asset:property": "Code"
      },
      "Properties": {
        "Code": {
          "S3Bucket": {
            "Ref": "deploymentBucketName"
          },
          "S3Key": {
            "Ref": "s3Key"
          }
        },
        "Handler": "index.handler",
        "FunctionName": {
          "Fn::If": [
            "ShouldNotCreateEnvResources",
            "fooapi",
            {
              "Fn::Join": [
                "",
                [
                  "fooapi",
                  "-",
                  {
                    "Ref": "env"
                  }
                ]
              ]
            }
          ]
        },
        "Environment": {
          "Variables": {
            "ENV": {
              "Ref": "env"
            },
            "REGION": {
              "Ref": "AWS::Region"
            }
          }
        },
        "Role": {
          "Fn::GetAtt": [
            "LambdaExecutionRole",
            "Arn"
          ]
        },
        "Runtime": "python3.9",
        "Layers": [],
        "Timeout": 25
      }
    },
```

## Comment 26 by user8 (2023-07-22)

@user4 davidhewitt

I use AWS CDK to build and deploy the lambda and api gateway
- https://docs.aws.amazon.com/cdk/api/v2/docs/aws-cdk-lib.aws_lambda.Function.html
- https://docs.aws.amazon.com/cdk/api/v2/docs/aws-cdk-lib.aws_apigateway.RestApi.html

I don't think it's this, because switching back to `fastapi==0.99.1` works without any changes to the CDK infrastructure code.

As for the Python code, I'm using bare minimum fastapi (https://github.com/tiangolo/fastapi) and mangum (https://github.com/jordaneremieff/mangum).

## Comment 27 by user10 (2023-07-28)

Try the latest version of fastapi [0.100.1](https://github.com/tiangolo/fastapi/releases/tag/0.100.1). It seems to have this issue fixed.

## Comment 28 by user11 (2023-08-06)

_Posting this in case it helps someone else like me._ I was running into the same issue, but the architecture was set properly. However, I was **building the AWS Lambda package under Python 3.10** and trying to **run it with Python 3.11**. It was resulting in the same issue.  
So, as a heads up, also check that the Python version you use to bundle the dependencies matches the runtime one if you have Pydantic as a dependency.

## Comment 29 by user12 (2023-08-07)

same issue, unfortunately, no prebuilt pydantic_core for arm64 linux

## Comment 30 by user4 (2023-08-09)

@user12 we do ship `pydantic_core` for arm64 linux (check https://pypi.org/project/pydantic-core/#files), perhaps some more context about your issue can explain why they are not getting installed in your case?

## Comment 31 by user12 (2023-08-10)

> @user12 we do ship `pydantic_core` for arm64 linux (check https://pypi.org/project/pydantic-core/#files), perhaps some more context about your issue can explain why they are not getting installed in your case?

Thanks for letting me know @user4 , my bad for missing it, somehow, it doesn't get resolved properly when installing fastapi on docker with amazon linux2. I am about to leave on holiday for 3 weeks but I'll try to squeeze in a reproducible example as I really love pydantic and the community!

## Comment 32 by user13 (2023-08-15)

> @user4 I got this error with `fastapi==0.100.0` and Python 3.8 on AWS lambda. I confirm it's using x86_64 architecture, and if I switch back to `fastapi==0.99.1` then I don't get the error. Any suggestions on how to fix this?

changing to `fastapi==0.99.1   pydantic==1.10.12` resolved my issue

## Comment 33 by user4 (2023-08-16)

You should not need to downgrade pydantic as the solution. If you can share more details about your build, perhaps I can offer some ideas how to fix your pydantic V2 installation.

## Comment 34 by user14 (2023-08-29)

So this is convoluted, but I found a solution for my specific setup at least - if you use GitHub Actions (running on `ubuntu-latest`), [serverless framework](https://www.serverless.com/), the [serverless-python-requirements](https://www.serverless.com/plugins/serverless-python-requirements) plugin, and a lambda running on `arm64`. 

Add the following to your `serverless.yml` custom configuration for `pythonRequirements` and change to your appropriate python version. 

```
dockerizePip: true
dockerImage: public.ecr.aws/sam/build-python3.10:latest-arm64
dockerRunCmdExtraArgs: [ '--platform', 'linux/arm64/v8' ]
```

My lambda is running on `arm64` architecture and the configuration below forces the requirements to be installed on the same architecture, so that the `pydantic_core` package for the right architecture is then installed.

However, GitHub Actions needs to be able to run that image on it's non-compatible architecture, so you have to add a setup step in your workflow before the call to deploy with serverless to setup [QEMU](https://www.qemu.org/) binaries, a machine emulator that will let docker run on foreign architecture (you can use [this GitHub Action](https://github.com/docker/setup-qemu-action) with its defaults).

There might be a more lightweight solution out there, but this worked for me at least and hopefully can help someone else out.

## Comment 35 by user15 (2023-08-29)

Hitting this issue as well.

I'm using 3.11 with my CDK: 

```
 const lambda = new Function(this, 'MyLittleLambda', {
        runtime: Runtime.PYTHON_3_11,
        handler: 'app.handler',
        code: Code.fromBucket(bundleBucket, 'lambda/lambda.zip'),
        vpc: vpc_prop,
        architecture: Architecture.ARM_64,
 })

```
And bundling my dependencies in a .zip that looks like: 
 
```
root/
---- app.py
---- pydantic_core/
```
I have made sure when installing dependencies via pip that I am using a 3.11. I am also making sure I am using ```Architecture.Arm_64```

Any other suggestions or ideas for testing this? 

**Edit:** Confirming that: 

> changing to fastapi==0.99.1   pydantic==1.10.12 resolved my issue

Fixed my issue as well! 

## Comment 36 by user4 (2023-08-30)

@user15 how did you build the .zip file? Did you download and extract the arm64 wheel for `pydantic-core`?

Note that anyone who is "fixing" this issue by downgrading to pydantic v1 is probably still using the wrong architecture for the v1 wheel. The difference is that in v1 we shipped Cython-compiled code, which I understand will fallback to the pure Python implementation when imported in the wrong architecture. So by downgrading you're likely leaving a lot of performance wins out. 

## Comment 37 by user15 (2023-08-30)

@user4  - Steps are as follows: 

1. Create a venv for 3.11
2. Install dependencies: ```pip install -r requirements.txt -t ./lambda-code```
3. Copy source code to lambda-dir: ```cp -r ./src/* ./lambda-code/```
4. zip up lambda and upload to AWS (there is slightly more nuance here with CDK but this is the basic workflow)

> Did you download and extract the arm64 wheel for pydantic-core?

Are these steps documented somewhere? Reason I ask is I have been using FastAPI and Pydantic for a couple years now (love both of these projects dearly) and I never had to do the steps you mentioned. Totally willing to adapt / change. I'll also be the first to admit I am not a great python developer hence my ask for docs. If I can help contribute in this regard, let me know. 

## Comment 38 by user4 (2023-08-30)

The gotcha with `pip install` is that it will install precompiled wheels for your **current platform** (which is probably linux x86_64). You would have a similar problem if you ran those steps on macOS, you'd download and unpack macOS wheel which then wouldn't work on the linux lambda.

----

**Easy fix - run pip in docker**

The easiest solution is to run the `pip install` command in docker, with emulation for arm architecture.

One-liner to copy-paste:

```bash
mkdir ./lambda-code && docker run --platform aarch64 -u $(id -u):$(id -g) -v ./lambda-code:/lambda-code -v ./requirements.txt:/requirements.txt -v ~/.cache/pip:/.cache/pip python:3.11 pip install -r /requirements.txt -t /lambda-code
```

Commented explanation of the command:

```bash
docker run
    --platform aarch64                       # this is the most important bit - run the docker image as arm64
    -v ./lambda-code:/lambda-code            # mount your desired install directory, so pip can write there
    -v ./requirements.txt:/requirements.txt  # mount your requirements file, so pip can read it
    -v ~/.cache/pip:/.cache/pip              # mount the pip cache, to avoid downloading all dependencies each time
    -u $(id -u):$(id -g)                     # so the installed files and any new cache entries are owned by your user, not root
    python:3.11                              # image to run, replace 3.11 with desired python version
    pip install -r /requirements.txt -t /lambda-code
```

example result of install with `pydantic` and `fastapi` in requirements.txt:

```bash
david@david-pc:~/dev$ ls -l ./lambda-code
total 184
drwxr-xr-x 2 david david   4096 Aug 30 16:53 __pycache__
drwxr-xr-x 3 david david   4096 Aug 30 16:53 annotated_types
drwxr-xr-x 3 david david   4096 Aug 30 16:53 annotated_types-0.5.0.dist-info
drwxr-xr-x 7 david david   4096 Aug 30 16:53 anyio
drwxr-xr-x 2 david david   4096 Aug 30 16:53 anyio-3.7.1.dist-info
drwxr-xr-x 7 david david   4096 Aug 30 16:53 fastapi
drwxr-xr-x 3 david david   4096 Aug 30 16:53 fastapi-0.103.0.dist-info
drwxr-xr-x 3 david david   4096 Aug 30 16:53 idna
drwxr-xr-x 2 david david   4096 Aug 30 16:53 idna-3.4.dist-info
drwxr-xr-x 6 david david   4096 Aug 30 16:53 pydantic
drwxr-xr-x 3 david david   4096 Aug 30 16:53 pydantic-2.3.0.dist-info
drwxr-xr-x 3 david david   4096 Aug 30 16:53 pydantic_core
drwxr-xr-x 3 david david   4096 Aug 30 16:53 pydantic_core-2.6.3.dist-info
drwxr-xr-x 4 david david   4096 Aug 30 16:53 sniffio
drwxr-xr-x 2 david david   4096 Aug 30 16:53 sniffio-1.3.0.dist-info
drwxr-xr-x 4 david david   4096 Aug 30 16:53 starlette
drwxr-xr-x 3 david david   4096 Aug 30 16:53 starlette-0.27.0.dist-info
drwxr-xr-x 2 david david   4096 Aug 30 16:53 typing_extensions-4.7.1.dist-info
-rw-r--r-- 1 david david 111082 Aug 30 16:53 typing_extensions.py

david@david-pc:~/dev$ ls -l ./lambda-code/pydantic_core
total 4244
-rw-r--r-- 1 david david    4111 Aug 30 16:53 __init__.py
drwxr-xr-x 2 david david    4096 Aug 30 16:53 __pycache__
-rwxr-xr-x 1 david david 4164552 Aug 30 16:53 _pydantic_core.cpython-311-aarch64-linux-gnu.so
-rw-r--r-- 1 david david   29859 Aug 30 16:53 _pydantic_core.pyi
-rw-r--r-- 1 david david  133171 Aug 30 16:53 core_schema.py
-rw-r--r-- 1 david david       0 Aug 30 16:53 py.typed
```

Note the `pydantic_core` compiled code is `_pydantic_core.cpython-311-aarch64-linux-gnu.so` - aarch64 confirms we've got an arm64 install.

----

**Harder fix - manually patch native dependencies to the correct architecture**

You can use `pip install` without docker if you like, but it's a lot more painful IMO. After running your steps [above](https://github.com/pydantic/pydantic/issues/6557#issuecomment-1699322340) you could do an in-place replacement of `pydantic_core` to use arm64 instead:

```bash
pip install --upgrade --platform manylinux_2_17_aarch64 --only-binary=:all: pydantic-core==2.6.0 -t ./lambda-code
```

To do this you need to know:
1. the full platform tag of the pydantic_core you want to install - in this case `manylinux_2_17_aarch64` - this may change over time, you can find the available wheels at https://pypi.org/project/pydantic-core/#files
2. the exact `pydantic-core` version which you need to replace, because `pydantic` currently pins to an exact `pydantic-core` for each `pydantic` release 

... and you'll have to repeat this replacement for _every_ native dependency which you installed (numpy, pandas, cryptography etc)

## Comment 39 by user16 (2023-08-30)

Hi
Recently we have had the same problem deploying with serverless, error faces in the same way, error messages related with pydantic-core.

The solution was set python runtime version in layer declaration.

```yaml
service: app
plugins:
- serverless-python-requirements
- serverless-localstack
provider:
  name: aws
  environment:
    STAGE: ${self:provider.stage, self:custom.defaultStage}
    runtime: "python3.11"
  memorySize: 128
  timeout: 30
  stage: ${opt:stage, "dev"}
  region: us-west-1
  deploymentBucket:
    name: the-bucket-xx

package:
  individually: true
  patterns: {}
custom:
  pythonRequirements:
    usePoetry: true
    dockerizePip: true
    slim: true
    layer:
      name: the-layer-xxx
      description: Dependencies of app
      compatibleRuntimes:
        - "python3.11"
    useDownloadCache: true
    useStaticCache: true
  defaultStage: "local"
```
Packages versions:

- pydantic = 2.3.0
- pydantic-settings = 2.0.3
-  pydantic-core = 2.6.0
- fastapi = 0.100.0


![imagen](https://github.com/pydantic/pydantic/assets/5661038/352c3264-b17d-4310-b485-ba94b9e8bba2)


That fix the *pydantic-core*  issue

## Comment 40 by user17 (2023-09-08)

Is it not a good approach to just include 'pydantic' in the 'requirements.txt' due to the aforementioned issues?
I can't fix it so, put in requirements.txt 🫥

## Comment 41 by user18 (2023-09-18)

I was facing this issue this week, it seems that pydantic > 2.0.0 is not being handled properly by AWS Lambda.
Thus, changing to fastapi==0.99.1 pydantic==1.10.12 resolved my issue

## Comment 42 by user19 (2023-10-04)

I encountered this problem using Mangum to make a lambda handle a FastAPI app. This [SO question](https://stackoverflow.com/questions/76650856/no-module-named-pydantic-core-pydantic-core-in-aws-lambda-though-library-is-i) suggested it had to do with the architecture. I ended up packaging and building my zip file inside an Ubuntu container which seems to have solved the issue for me. 

Solution: Don't build the library dependencies on a M1, use a real or simulated ARM or X_86 processor. 

## Comment 43 by user4 (2023-10-04)

> Solution: Don't build the library dependencies on a M1, use a real or simulated ARM or X_86 processor.

More precisely: if your local machine architecture doesn't match the lambda you are trying to build for, you will need to build on an emulated architecture which matches the lambda.

EDIT: local machine architecture **and OS**

## Comment 44 by user15 (2023-10-04)

> > Solution: Don't build the library dependencies on a M1, use a real or simulated ARM or X_86 processor.
> 
> More precisely: if your local machine architecture doesn't match the lambda you are trying to build for, you will need to build on an emulated architecture which matches the lambda.

Hmm. I was using ARM architecture for my CDK mentioned in one of my previous comments: https://github.com/pydantic/pydantic/issues/6557#issuecomment-1698070751 and still had issue. 

## Comment 45 by user4 (2023-10-04)

Right, but your CDK build just extracts from a zipfile, and what architecture was the machine you ran `pip` with as per https://github.com/pydantic/pydantic/issues/6557#issuecomment-1699456562 ?

## Comment 46 by user15 (2023-10-04)

> Right, but your CDK build just extracts from a zipfile, and what architecture was the machine you ran `pip` with as per [#6557 (comment)](https://github.com/pydantic/pydantic/issues/6557#issuecomment-1699456562) ?

M1 - ARM

## Comment 47 by user4 (2023-10-04)

Ah right; you'll also need the OS to match the lambda (so I guess building on macOS without docker is unlikely to ever succeed). Updated [my comment above](https://github.com/pydantic/pydantic/issues/6557#issuecomment-1746803150).

## Comment 48 by user4 (2023-10-05)

Just noticed that Amazon has documentation on this which recommends passing the `--platform` flag to `pip`: https://docs.aws.amazon.com/lambda/latest/dg/python-package.html#python-package-native-libraries

(This is the alternative to using pip in docker [which I suggested above](https://github.com/pydantic/pydantic/issues/6557#issuecomment-1699456562).)

## Comment 49 by user20 (2023-10-05)

Im not even using fastapi, just intalled langchain, and boom! lambda doesnt work because pydantic_core is not in the library, but when i check my zip file, the library is there.

## Comment 50 by user20 (2023-10-05)

> Just noticed that Amazon has documentation on this which recommends passing the `--platform` flag to `pip`: https://docs.aws.amazon.com/lambda/latest/dg/python-package.html#python-package-native-libraries

This suggestion of yours works like a miracle! Its working on my end now. Thank you so much.

## Comment 51 by user21 (2023-10-10)

> Just noticed that Amazon has documentation on this which recommends passing the `--platform` flag to `pip`: https://docs.aws.amazon.com/lambda/latest/dg/python-package.html#python-package-native-libraries
> 
> (This is the alternative to using pip in docker [which I suggested above](https://github.com/pydantic/pydantic/issues/6557#issuecomment-1699456562).)

This has helped me resolve the issue. Thank you! 🎉 

## Comment 52 by user22 (2023-10-17)

> Just noticed that Amazon has documentation on this which recommends passing the `--platform` flag to `pip`: https://docs.aws.amazon.com/lambda/latest/dg/python-package.html#python-package-native-libraries
> 
> (This is the alternative to using pip in docker [which I suggested above](https://github.com/pydantic/pydantic/issues/6557#issuecomment-1699456562).)

This did the job! Thank you!!

## Comment 53 by user23 (2023-11-04)

We are also experiencing the same problem while building using Bazel.
Effectively, this issue blocks us from migrating to pydantic 2.x
Building and runtime platforms are the same (arm)

## Comment 54 by user24 (2023-11-21)

> Just noticed that Amazon has documentation on this which recommends passing the `--platform` flag to `pip`: https://docs.aws.amazon.com/lambda/latest/dg/python-package.html#python-package-native-libraries
> 
> (This is the alternative to using pip in docker [which I suggested above](https://github.com/pydantic/pydantic/issues/6557#issuecomment-1699456562).)

this worked for me!!

## Comment 55 by user25 (2023-11-23)

I had the same issue, and I then used docker to resolve this. Basically, once you have docker setup on the machine, I then 
run - 
"docker run -it --rm -v "$PWD":/var/task --entrypoint /bin/bash public.ecr.aws/lambda/python:3.11"
then - 
"pip install pydantic_core -t ."
the files generated will be the pydantic_core files specifically corresponding to lambda runtime python-3.11. After that I just merged the files to my dependency package, zip and uploaded the package to a lambda layer above my lambda function.

I hope that will help someone.

## Comment 56 by user26 (2023-11-27)

> Just noticed that Amazon has documentation on this which recommends passing the `--platform` flag to `pip`: https://docs.aws.amazon.com/lambda/latest/dg/python-package.html#python-package-native-libraries
> 
> (This is the alternative to using pip in docker [which I suggested above](https://github.com/pydantic/pydantic/issues/6557#issuecomment-1699456562).)

It is worth noting that the value passed to `--platform` is crucial: I tried values you would typically expect to be valid, e.g. `linux_x86_64`, but that fails with `ERROR: No matching distribution found for aiohttp==3.8.6` (`aiohttp` presumably being the first package to install).

[`pip`](https://pip.pypa.io/en/stable/cli/pip_install) doesn't bother to [document valid values](https://stackoverflow.com/a/49673284) - and looking at the comment to that SO answer (or [this](https://stackoverflow.com/a/59086561), [this](https://stackoverflow.com/a/58243950) or [this one](https://stackoverflow.com/a/45814667)), there seems to have been e.g. `manylinux1_x86_64` in the past - which today fails as well. AWS docs to the rescue.

Not sure if the `--implementation cp` argument is required - I don't pass it and things seem to work without it. Again, `pip` fails to provide any useful documentation - the page referenced above mentions `pp`, `jy`, `cp` and `ip`, but I don't think anyone knows what those values mean.

## Comment 57 by user27 (2023-11-28)

> Just noticed that Amazon has documentation on this which recommends passing the `--platform` flag to `pip`: https://docs.aws.amazon.com/lambda/latest/dg/python-package.html#python-package-native-libraries
> 
> (This is the alternative to using pip in docker [which I suggested above](https://github.com/pydantic/pydantic/issues/6557#issuecomment-1699456562).)

This solution work out for me, thank you for this reference 😊.

fastapi==0.104.1
pydantic==2.5.2

## Comment 58 by user28 (2023-12-06)

I'm facing the same issue trying to write a lambda function within AWS Amplify.

I coded my lambda using python 3.10, it uses a package that has inner dependencies with:
```
pydantic==2.5.2
pydantic-core==2.14.5
```
as per AWS Amplify doc I used `pipenv` to create `Pipfile` and `Pipfile.lock`.  I built and deployed the function running `amplify push` but when I tried to test it I got:

`[ERROR] Runtime.ImportModuleError: Unable to import module 'index': No module named 'pydantic_core._pydantic_core' Traceback (most recent call last):`

I got the same error running `amplify push` on macOS and Windows, even if, as expected, `Pipfile` and `Pipfile.lock` did not changed.

To the best of my knowledge I cannot find an equivalent of `pip --platform` as mentioned by @user4 [here](https://github.com/pydantic/pydantic/issues/6557#issuecomment-1748247219) to be used with `pipenv`. 

Any suggestion is more than welcomed!

## Comment 59 by user29 (2023-12-20)

> I'm facing the same issue trying to write a lambda function within AWS Amplify.
> 
> I coded my lambda using python 3.10, it uses a package that has inner dependencies with:
> 
> ```
> pydantic==2.5.2
> pydantic-core==2.14.5
> ```
> 
> as per AWS Amplify doc I used `pipenv` to create `Pipfile` and `Pipfile.lock`. I built and deployed the function running `amplify push` but when I tried to test it I got:
> 
> `[ERROR] Runtime.ImportModuleError: Unable to import module 'index': No module named 'pydantic_core._pydantic_core' Traceback (most recent call last):`
> 
> I got the same error running `amplify push` on macOS and Windows, even if, as expected, `Pipfile` and `Pipfile.lock` did not changed.
> 
> To the best of my knowledge I cannot find an equivalent of `pip --platform` as mentioned by @user4 [here](https://github.com/pydantic/pydantic/issues/6557#issuecomment-1748247219) to be used with `pipenv`.
> 
> Any suggestion is more than welcomed!

I had a similar issue and figured out that they old package was still included in the Lambda build...
Deleting everything below `/Users/{USERNAME}/.local/share/virtualenvs/` solved my issue

## Comment 60 by user30 (2023-12-23)

For anyone facing this issues with [serverless](https://www.serverless.com) and aws lambda. Following may help. This issue is due to different architectures. 
I was using `public.ecr.aws/sam/build-python3.11:latest`, this image comes with `arm64` architecture. You can confirm this with `docker image inspect public.ecr.aws/sam/build-python3.11:latest | grep "Architecture"`. 
You can use the `x86_64` image by using `public.ecr.aws/sam/build-python3.11:latest-x86_64` 

## Comment 61 by user31 (2024-01-03)

Just solved this error. For me the issue was occurring because I was using python 3.12 in AWS and in my layer. Once I switched both of them to 3.10 all worked just fine. 

## Comment 62 by user32 (2024-01-11)

> > Just noticed that Amazon has documentation on this which recommends passing the `--platform` flag to `pip`: https://docs.aws.amazon.com/lambda/latest/dg/python-package.html#python-package-native-libraries
> > (This is the alternative to using pip in docker [which I suggested above](https://github.com/pydantic/pydantic/issues/6557#issuecomment-1699456562).)
> 
> This solution work out for me, thank you for this reference 😊.
> 
> fastapi==0.104.1 pydantic==2.5.2

Can you share what did you do? I checked the link, but couldnt find out. in importing openai, I faced with this error. really dont have any idea about it.

## Comment 63 by user28 (2024-01-11)

> I'm facing the same issue trying to write a lambda function within AWS Amplify.
> 
> I coded my lambda using python 3.10, it uses a package that has inner dependencies with:
> 
> ```
> pydantic==2.5.2
> pydantic-core==2.14.5
> ```
> 
> as per AWS Amplify doc I used `pipenv` to create `Pipfile` and `Pipfile.lock`. I built and deployed the function running `amplify push` but when I tried to test it I got:
> 
> `[ERROR] Runtime.ImportModuleError: Unable to import module 'index': No module named 'pydantic_core._pydantic_core' Traceback (most recent call last):`
> 
> I got the same error running `amplify push` on macOS and Windows, even if, as expected, `Pipfile` and `Pipfile.lock` did not changed.
> 
> To the best of my knowledge I cannot find an equivalent of `pip --platform` as mentioned by @user4 [here](https://github.com/pydantic/pydantic/issues/6557#issuecomment-1748247219) to be used with `pipenv`.
> 
> Any suggestion is more than welcomed!

I solved this using a Lambda Layer with all my deps, also in order to be sure about platforms and architecture I created it using a Cloud9 instance.

## Comment 64 by user29 (2024-01-11)

For amplify you have no other option than this or running the build only in the pipeline with the right architecture (instead on your local environment)

> > I'm facing the same issue trying to write a lambda function within AWS Amplify.
> > I coded my lambda using python 3.10, it uses a package that has inner dependencies with:
> > ```
> > pydantic==2.5.2
> > pydantic-core==2.14.5
> > ```
> > 
> > 
> >     
> >       
> >     
> > 
> >       
> >     
> > 
> >     
> >   
> > as per AWS Amplify doc I used `pipenv` to create `Pipfile` and `Pipfile.lock`. I built and deployed the function running `amplify push` but when I tried to test it I got:
> > `[ERROR] Runtime.ImportModuleError: Unable to import module 'index': No module named 'pydantic_core._pydantic_core' Traceback (most recent call last):`
> > I got the same error running `amplify push` on macOS and Windows, even if, as expected, `Pipfile` and `Pipfile.lock` did not changed.
> > To the best of my knowledge I cannot find an equivalent of `pip --platform` as mentioned by @user4 [here](https://github.com/pydantic/pydantic/issues/6557#issuecomment-1748247219) to be used with `pipenv`.
> > Any suggestion is more than welcomed!
> 
> I solved this using a Lambda Layer with all my deps, also in order to be sure about platforms and architecture I created it using a Cloud9 instance.


## Comment 65 by user33 (2024-01-18)

I am writing a lambda function with openai as well and I have used a lambda layer where I pip installed openai on my local machine zipped the file and uploaded it as a layer it has pydantic core I still keep facing the same issue. I have chnaged the versions from 3.12 to 3.10 to even 3.8 but nothing seems to work at all. What do I do?

## Comment 66 by user30 (2024-01-18)

@user33 , I would recommend to check your system's and lambda's architecture 
> For anyone facing this issues with [serverless](https://www.serverless.com/) and aws lambda. Following may help. This issue is due to different architectures. I was using public.ecr.aws/sam/build-python3.11:latest, this image comes with arm64 architecture. You can confirm this with docker image inspect public.ecr.aws/sam/build-python3.11:latest | grep "Architecture". You can use the x86_64 image by using public.ecr.aws/sam/build-python3.11:latest-x86_64

## Comment 67 by user33 (2024-01-18)

> @user33 , I would recommend to check your system's and lambda's architecture
> 
> > For anyone facing this issues with [serverless](https://www.serverless.com/) and aws lambda. Following may help. This issue is due to different architectures. I was using public.ecr.aws/sam/build-python3.11:latest, this image comes with arm64 architecture. You can confirm this with docker image inspect public.ecr.aws/sam/build-python3.11:latest | grep "Architecture". You can use the x86_64 image by using public.ecr.aws/sam/build-python3.11:latest-x86_64

I tried changing the architecture to arm64 also for both the lambda func as well as the layer but still the same issue. Any other suggestions what I could do I am also working on 3.12. 
 

## Comment 68 by user34 (2024-01-24)

> > > Just noticed that Amazon has documentation on this which recommends passing the `--platform` flag to `pip`: https://docs.aws.amazon.com/lambda/latest/dg/python-package.html#python-package-native-libraries
> > > (This is the alternative to using pip in docker [which I suggested above](https://github.com/pydantic/pydantic/issues/6557#issuecomment-1699456562).)
> > 
> > 
> > This solution work out for me, thank you for this reference 😊.
> > fastapi==0.104.1 pydantic==2.5.2
> 
> Can you share what did you do? I checked the link, but couldnt find out. in importing openai, I faced with this error. really dont have any idea about it.

In order to install pydantic-core I executed the A[WS Documentation recommended command ](https://docs.aws.amazon.com/lambda/latest/dg/python-package.html#python-package-native-libraries)
pip install \
--platform manylinux2014_x86_64 \
--target=package \
--implementation cp \
--python-version 3.x \
--only-binary=:all: --upgrade \
<package_name>

However, I had to add an additional platform name: 'manylinux_2_17_x86_64'. 'pydantic-core' appears to have a non-standard / misleading naming structure for uploading files. While the files are suffixed with 'manylinux2014_x86_64', the pip installer did not register it as the 'platform' name. It needed 'manylinux_2_17_x86_64' as the platform name. This installed it in a version that was compatiable with my x86_64, python version 3.9 Lambda. 



## Comment 69 by user35 (2024-02-06)

> Hi Recently we have had the same problem deploying with serverless, error faces in the same way, error messages related with pydantic-core.
> 
> The solution was set python runtime version in layer declaration.
> 
> ```yaml
> service: app
> plugins:
> - serverless-python-requirements
> - serverless-localstack
> provider:
>   name: aws
>   environment:
>     STAGE: ${self:provider.stage, self:custom.defaultStage}
>     runtime: "python3.11"
>   memorySize: 128
>   timeout: 30
>   stage: ${opt:stage, "dev"}
>   region: us-west-1
>   deploymentBucket:
>     name: the-bucket-xx
> 
> package:
>   individually: true
>   patterns: {}
> custom:
>   pythonRequirements:
>     usePoetry: true
>     dockerizePip: true
>     slim: true
>     layer:
>       name: the-layer-xxx
>       description: Dependencies of app
>       compatibleRuntimes:
>         - "python3.11"
>     useDownloadCache: true
>     useStaticCache: true
>   defaultStage: "local"
> ```
> 
> Packages versions:
> 
> * pydantic = 2.3.0
> * pydantic-settings = 2.0.3
> * pydantic-core = 2.6.0
> * fastapi = 0.100.0
> 
> ![imagen](https://private-user-images.githubusercontent.com/5661038/264419821-352c3264-b17d-4310-b485-ba94b9e8bba2.png?jwt=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJnaXRodWIuY29tIiwiYXVkIjoicmF3LmdpdGh1YnVzZXJjb250ZW50LmNvbSIsImtleSI6ImtleTUiLCJleHAiOjE3MDcyMDk0NDksIm5iZiI6MTcwNzIwOTE0OSwicGF0aCI6Ii81NjYxMDM4LzI2NDQxOTgyMS0zNTJjMzI2NC1iMTdkLTQzMTAtYjQ4NS1iYTk0YjllOGJiYTIucG5nP1gtQW16LUFsZ29yaXRobT1BV1M0LUhNQUMtU0hBMjU2JlgtQW16LUNyZWRlbnRpYWw9QUtJQVZDT0RZTFNBNTNQUUs0WkElMkYyMDI0MDIwNiUyRnVzLWVhc3QtMSUyRnMzJTJGYXdzNF9yZXF1ZXN0JlgtQW16LURhdGU9MjAyNDAyMDZUMDg0NTQ5WiZYLUFtei1FeHBpcmVzPTMwMCZYLUFtei1TaWduYXR1cmU9NDZiN2RlMjNmYmNjMjQ4OWQ2MjhjNjZkMDc0N2QxYTQyZGRhMDAyYmJiNjdhZjgzZjFkYjFlMmU0ODFhNmQ4NCZYLUFtei1TaWduZWRIZWFkZXJzPWhvc3QmYWN0b3JfaWQ9MCZrZXlfaWQ9MCZyZXBvX2lkPTAifQ.J_4-SQ4e0YUQY7RxtZlUWDyYuJQJbNGruSF3KfDz45k)
> 
> That fix the _pydantic-core_ issue

Your setting doesn't have anything regards architecture :|  this issue is related to architecture mismatch problem

## Comment 70 by user35 (2024-02-06)

```
-MacBook-Pro fastapi-serverless % pip install \           
--platform manylinux2014_aarch64 \
--target=package \
--implementation cp \
--python-version 3.11 \
--only-binary=:all: --upgrade \
"fastapi[all]"
Collecting fastapi[all]
  Obtaining dependency information for fastapi[all] from https://files.pythonhosted.org/packages/bf/97/60351307ab4502908d29f64f2801a36709a3f1888447bb328bc373d6ca0e/fastapi-0.109.2-py3-none-any.whl.metadata
  Using cached fastapi-0.109.2-py3-none-any.whl.metadata (25 kB)
Collecting pydantic!=1.8,!=1.8.1,!=2.0.0,!=2.0.1,!=2.1.0,<3.0.0,>=1.7.4 (from fastapi[all])
  Obtaining dependency information for pydantic!=1.8,!=1.8.1,!=2.0.0,!=2.0.1,!=2.1.0,<3.0.0,>=1.7.4 from https://files.pythonhosted.org/packages/db/dc/afecbd9650f486889181c6d1a0d675b580c06253ea7e304588e4c7485bdb/pydantic-2.6.1-py3-none-any.whl.metadata
  Using cached pydantic-2.6.1-py3-none-any.whl.metadata (83 kB)
Collecting starlette<0.37.0,>=0.36.3 (from fastapi[all])
  Obtaining dependency information for starlette<0.37.0,>=0.36.3 from https://files.pythonhosted.org/packages/eb/f7/372e3953b6e6fbfe0b70a1bb52612eae16e943f4288516480860fcd4ac41/starlette-0.36.3-py3-none-any.whl.metadata
  Using cached starlette-0.36.3-py3-none-any.whl.metadata (5.9 kB)
Collecting typing-extensions>=4.8.0 (from fastapi[all])
  Obtaining dependency information for typing-extensions>=4.8.0 from https://files.pythonhosted.org/packages/b7/f4/6a90020cd2d93349b442bfcb657d0dc91eee65491600b2cb1d388bc98e6b/typing_extensions-4.9.0-py3-none-any.whl.metadata
  Using cached typing_extensions-4.9.0-py3-none-any.whl.metadata (3.0 kB)
Collecting email-validator>=2.0.0 (from fastapi[all])
  Obtaining dependency information for email-validator>=2.0.0 from https://files.pythonhosted.org/packages/09/68/d237a603d524ba052e292d71c89939bfa70e3ec7963b255cc3ef7a8770a0/email_validator-2.1.0.post1-py3-none-any.whl.metadata
  Using cached email_validator-2.1.0.post1-py3-none-any.whl.metadata (25 kB)
Collecting httpx>=0.23.0 (from fastapi[all])
  Obtaining dependency information for httpx>=0.23.0 from https://files.pythonhosted.org/packages/39/9b/4937d841aee9c2c8102d9a4eeb800c7dad25386caabb4a1bf5010df81a57/httpx-0.26.0-py3-none-any.whl.metadata
  Using cached httpx-0.26.0-py3-none-any.whl.metadata (7.6 kB)
Collecting itsdangerous>=1.1.0 (from fastapi[all])
  Using cached itsdangerous-2.1.2-py3-none-any.whl (15 kB)
Collecting jinja2>=2.11.2 (from fastapi[all])
  Obtaining dependency information for jinja2>=2.11.2 from https://files.pythonhosted.org/packages/30/6d/6de6be2d02603ab56e72997708809e8a5b0fbfee080735109b40a3564843/Jinja2-3.1.3-py3-none-any.whl.metadata
  Using cached Jinja2-3.1.3-py3-none-any.whl.metadata (3.3 kB)
Collecting orjson>=3.2.1 (from fastapi[all])
  Obtaining dependency information for orjson>=3.2.1 from https://files.pythonhosted.org/packages/af/de/81428e091916e46d1b0b5501c07f52ae7b1f6d38242e9c3ce8778c00f529/orjson-3.9.13-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl.metadata
  Downloading orjson-3.9.13-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl.metadata (49 kB)
     ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 49.4/49.4 kB 129.8 kB/s eta 0:00:00
Collecting pydantic-extra-types>=2.0.0 (from fastapi[all])
  Obtaining dependency information for pydantic-extra-types>=2.0.0 from https://files.pythonhosted.org/packages/d2/1e/8c9021519140f813a6b4d78cd4257b3290c559859bf96a858936acc2e78a/pydantic_extra_types-2.5.0-py3-none-any.whl.metadata
  Using cached pydantic_extra_types-2.5.0-py3-none-any.whl.metadata (2.6 kB)
Collecting pydantic-settings>=2.0.0 (from fastapi[all])
  Obtaining dependency information for pydantic-settings>=2.0.0 from https://files.pythonhosted.org/packages/5d/c9/8042368e9a1e6e229b5ec5d88449441a3ee8f8afe09988faeb190af30248/pydantic_settings-2.1.0-py3-none-any.whl.metadata
  Using cached pydantic_settings-2.1.0-py3-none-any.whl.metadata (2.9 kB)
Collecting python-multipart>=0.0.7 (from fastapi[all])
  Obtaining dependency information for python-multipart>=0.0.7 from https://files.pythonhosted.org/packages/94/35/142fff3d85da49377ada6936ad9b776263549ab22656969b2fcd0bdb10f7/python_multipart-0.0.7-py3-none-any.whl.metadata
  Using cached python_multipart-0.0.7-py3-none-any.whl.metadata (2.5 kB)
Collecting pyyaml>=5.3.1 (from fastapi[all])
  Obtaining dependency information for pyyaml>=5.3.1 from https://files.pythonhosted.org/packages/5e/94/7d5ee059dfb92ca9e62f4057dcdec9ac08a9e42679644854dc01177f8145/PyYAML-6.0.1-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl.metadata
  Downloading PyYAML-6.0.1-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl.metadata (2.1 kB)
Collecting ujson!=4.0.2,!=4.1.0,!=4.2.0,!=4.3.0,!=5.0.0,!=5.1.0,>=4.0.1 (from fastapi[all])
  Obtaining dependency information for ujson!=4.0.2,!=4.1.0,!=4.2.0,!=4.3.0,!=5.0.0,!=5.1.0,>=4.0.1 from https://files.pythonhosted.org/packages/19/f3/1431713de9e5992e5e33ba459b4de28f83904233958855d27da820a101f9/ujson-5.9.0-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl.metadata
  Downloading ujson-5.9.0-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl.metadata (8.7 kB)
Collecting uvicorn[standard]>=0.12.0 (from fastapi[all])
  Obtaining dependency information for uvicorn[standard]>=0.12.0 from https://files.pythonhosted.org/packages/c7/f3/29caa83f5795b20ed3aca357c648f3ae995ff6ff08e38b22387017abbdc5/uvicorn-0.27.0.post1-py3-none-any.whl.metadata
  Using cached uvicorn-0.27.0.post1-py3-none-any.whl.metadata (6.4 kB)
Collecting dnspython>=2.0.0 (from email-validator>=2.0.0->fastapi[all])
  Obtaining dependency information for dnspython>=2.0.0 from https://files.pythonhosted.org/packages/b6/83/4a684a63d395007670bc95c1947c07045fe66141574e2f7e9e347df8499a/dnspython-2.5.0-py3-none-any.whl.metadata
  Using cached dnspython-2.5.0-py3-none-any.whl.metadata (5.8 kB)
Collecting idna>=2.0.0 (from email-validator>=2.0.0->fastapi[all])
  Obtaining dependency information for idna>=2.0.0 from https://files.pythonhosted.org/packages/c2/e7/a82b05cf63a603df6e68d59ae6a68bf5064484a0718ea5033660af4b54a9/idna-3.6-py3-none-any.whl.metadata
  Using cached idna-3.6-py3-none-any.whl.metadata (9.9 kB)
Collecting anyio (from httpx>=0.23.0->fastapi[all])
  Obtaining dependency information for anyio from https://files.pythonhosted.org/packages/bf/cd/d6d9bb1dadf73e7af02d18225cbd2c93f8552e13130484f1c8dcfece292b/anyio-4.2.0-py3-none-any.whl.metadata
  Using cached anyio-4.2.0-py3-none-any.whl.metadata (4.6 kB)
Collecting certifi (from httpx>=0.23.0->fastapi[all])
  Obtaining dependency information for certifi from https://files.pythonhosted.org/packages/ba/06/a07f096c664aeb9f01624f858c3add0a4e913d6c96257acb4fce61e7de14/certifi-2024.2.2-py3-none-any.whl.metadata
  Using cached certifi-2024.2.2-py3-none-any.whl.metadata (2.2 kB)
Collecting httpcore==1.* (from httpx>=0.23.0->fastapi[all])
  Obtaining dependency information for httpcore==1.* from https://files.pythonhosted.org/packages/56/ba/78b0a99c4da0ff8b0f59defa2f13ca4668189b134bd9840b6202a93d9a0f/httpcore-1.0.2-py3-none-any.whl.metadata
  Using cached httpcore-1.0.2-py3-none-any.whl.metadata (20 kB)
Collecting sniffio (from httpx>=0.23.0->fastapi[all])
  Using cached sniffio-1.3.0-py3-none-any.whl (10 kB)
Collecting h11<0.15,>=0.13 (from httpcore==1.*->httpx>=0.23.0->fastapi[all])
  Using cached h11-0.14.0-py3-none-any.whl (58 kB)
Collecting MarkupSafe>=2.0 (from jinja2>=2.11.2->fastapi[all])
  Obtaining dependency information for MarkupSafe>=2.0 from https://files.pythonhosted.org/packages/1c/cf/35fe557e53709e93feb65575c93927942087e9b97213eabc3fe9d5b25a55/MarkupSafe-2.1.5-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl.metadata
  Downloading MarkupSafe-2.1.5-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl.metadata (3.0 kB)
Collecting annotated-types>=0.4.0 (from pydantic!=1.8,!=1.8.1,!=2.0.0,!=2.0.1,!=2.1.0,<3.0.0,>=1.7.4->fastapi[all])
  Obtaining dependency information for annotated-types>=0.4.0 from https://files.pythonhosted.org/packages/28/78/d31230046e58c207284c6b2c4e8d96e6d3cb4e52354721b944d3e1ee4aa5/annotated_types-0.6.0-py3-none-any.whl.metadata
  Using cached annotated_types-0.6.0-py3-none-any.whl.metadata (12 kB)
Collecting pydantic-core==2.16.2 (from pydantic!=1.8,!=1.8.1,!=2.0.0,!=2.0.1,!=2.1.0,<3.0.0,>=1.7.4->fastapi[all])
  Obtaining dependency information for pydantic-core==2.16.2 from https://files.pythonhosted.org/packages/ba/cd/7344e100c17c4751224fabd6025ded7729e900ac5866febadec05b209479/pydantic_core-2.16.2-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl.metadata
  Downloading pydantic_core-2.16.2-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl.metadata (6.5 kB)
Collecting python-dotenv>=0.21.0 (from pydantic-settings>=2.0.0->fastapi[all])
  Obtaining dependency information for python-dotenv>=0.21.0 from https://files.pythonhosted.org/packages/6a/3e/b68c118422ec867fa7ab88444e1274aa40681c606d59ac27de5a5588f082/python_dotenv-1.0.1-py3-none-any.whl.metadata
  Using cached python_dotenv-1.0.1-py3-none-any.whl.metadata (23 kB)
Collecting click>=7.0 (from uvicorn[standard]>=0.12.0->fastapi[all])
  Obtaining dependency information for click>=7.0 from https://files.pythonhosted.org/packages/00/2e/d53fa4befbf2cfa713304affc7ca780ce4fc1fd8710527771b58311a3229/click-8.1.7-py3-none-any.whl.metadata
  Using cached click-8.1.7-py3-none-any.whl.metadata (3.0 kB)
Collecting httptools>=0.5.0 (from uvicorn[standard]>=0.12.0->fastapi[all])
  Obtaining dependency information for httptools>=0.5.0 from https://files.pythonhosted.org/packages/76/7a/45c5a9a2e9d21f7381866eb7b6ead5a84d8fe7e54e35208eeb18320a29b4/httptools-0.6.1-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl.metadata
  Downloading httptools-0.6.1-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl.metadata (3.6 kB)
Collecting uvloop!=0.15.0,!=0.15.1,>=0.14.0 (from uvicorn[standard]>=0.12.0->fastapi[all])
  Obtaining dependency information for uvloop!=0.15.0,!=0.15.1,>=0.14.0 from https://files.pythonhosted.org/packages/1f/c7/e494c367b0c6e6453f9bed5a78548f5b2ff49add36302cd915a91d347d88/uvloop-0.19.0-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl.metadata
  Downloading uvloop-0.19.0-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl.metadata (4.9 kB)
Collecting watchfiles>=0.13 (from uvicorn[standard]>=0.12.0->fastapi[all])
  Obtaining dependency information for watchfiles>=0.13 from https://files.pythonhosted.org/packages/0e/cf/126f0a8683f326d190c3539a769e45e747a80a5fcbf797de82e738c946ae/watchfiles-0.21.0-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl.metadata
  Downloading watchfiles-0.21.0-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl.metadata (4.9 kB)
Collecting websockets>=10.4 (from uvicorn[standard]>=0.12.0->fastapi[all])
  Obtaining dependency information for websockets>=10.4 from https://files.pythonhosted.org/packages/6e/a4/51a25e591d645df71ee0dc3a2c880b28e5514c00ce752f98a40a87abcd1e/websockets-12.0-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl.metadata
  Downloading websockets-12.0-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl.metadata (6.6 kB)
Using cached email_validator-2.1.0.post1-py3-none-any.whl (32 kB)
Using cached httpx-0.26.0-py3-none-any.whl (75 kB)
Using cached httpcore-1.0.2-py3-none-any.whl (76 kB)
Using cached Jinja2-3.1.3-py3-none-any.whl (133 kB)
Downloading orjson-3.9.13-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl (142 kB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 142.8/142.8 kB 655.9 kB/s eta 0:00:00
Using cached pydantic-2.6.1-py3-none-any.whl (394 kB)
Downloading pydantic_core-2.16.2-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl (1.9 MB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 1.9/1.9 MB 3.4 MB/s eta 0:00:00
Using cached pydantic_extra_types-2.5.0-py3-none-any.whl (21 kB)
Using cached pydantic_settings-2.1.0-py3-none-any.whl (11 kB)
Using cached python_multipart-0.0.7-py3-none-any.whl (22 kB)
Downloading PyYAML-6.0.1-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl (732 kB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 732.2/732.2 kB 24.9 MB/s eta 0:00:00
Using cached starlette-0.36.3-py3-none-any.whl (71 kB)
Using cached typing_extensions-4.9.0-py3-none-any.whl (32 kB)
Downloading ujson-5.9.0-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl (51 kB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 51.7/51.7 kB 3.8 MB/s eta 0:00:00
Using cached fastapi-0.109.2-py3-none-any.whl (92 kB)
Using cached annotated_types-0.6.0-py3-none-any.whl (12 kB)
Using cached anyio-4.2.0-py3-none-any.whl (85 kB)
Using cached click-8.1.7-py3-none-any.whl (97 kB)
Using cached dnspython-2.5.0-py3-none-any.whl (305 kB)
Downloading httptools-0.6.1-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl (324 kB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 324.8/324.8 kB 11.0 MB/s eta 0:00:00
Using cached idna-3.6-py3-none-any.whl (61 kB)
Downloading MarkupSafe-2.1.5-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl (29 kB)
Using cached python_dotenv-1.0.1-py3-none-any.whl (19 kB)
Downloading uvloop-0.19.0-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl (3.5 MB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 3.5/3.5 MB 9.5 MB/s eta 0:00:00
Downloading watchfiles-0.21.0-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl (1.3 MB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 1.3/1.3 MB 31.8 MB/s eta 0:00:00
Downloading websockets-12.0-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl (131 kB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 131.5/131.5 kB 9.2 MB/s eta 0:00:00
Using cached certifi-2024.2.2-py3-none-any.whl (163 kB)
Using cached uvicorn-0.27.0.post1-py3-none-any.whl (60 kB)
Installing collected packages: websockets, uvloop, ujson, typing-extensions, sniffio, pyyaml, python-multipart, python-dotenv, orjson, MarkupSafe, itsdangerous, idna, httptools, h11, dnspython, click, certifi, annotated-types, uvicorn, pydantic-core, jinja2, httpcore, email-validator, anyio, watchfiles, starlette, pydantic, httpx, pydantic-settings, pydantic-extra-types, fastapi
Successfully installed MarkupSafe-2.1.5 annotated-types-0.6.0 anyio-4.2.0 certifi-2024.2.2 click-8.1.7 dnspython-2.5.0 email-validator-2.1.0.post1 fastapi-0.109.2 h11-0.14.0 httpcore-1.0.2 httptools-0.6.1 httpx-0.26.0 idna-3.6 itsdangerous-2.1.2 jinja2-3.1.3 orjson-3.9.13 pydantic-2.6.1 pydantic-core-2.16.2 pydantic-extra-types-2.5.0 pydantic-settings-2.1.0 python-dotenv-1.0.1 python-multipart-0.0.7 pyyaml-6.0.1 sniffio-1.3.0 starlette-0.36.3 typing-extensions-4.9.0 ujson-5.9.0 uvicorn-0.27.0.post1 uvloop-0.19.0 watchfiles-0.21.0 websockets-12.0

```
I believe I use arm64 version but still got error on my lambda :( 

## Comment 71 by user35 (2024-02-06)

I guess it was something to do with cache (even though I cleaned it up) 

For whom had similar issue, I was able to build and deploy successfully from scratch. And I had to add layer manually (i dont know why) in aws console.

Here is my serverless.yml

```
service: fastapi-serverless
frameworkVersion: '3'

provider:
  name: aws
  runtime: python3.9
  architecture: arm64

functions:
  api:
    handler: app/main.handler
    events:
      - httpApi: '*'

plugins:
  - serverless-python-requirements

custom:
  pythonRequirements:
    dockerizePip: non-linux
    layer:
      name: fastapi-dep
      description: fast dependencies
      compatibleRuntimes:
        - python3.9
      compatibleArchitectures:
        - arm64
```

## Comment 72 by user36 (2024-02-06)

Hi All, I am using the following CDK code and facing the same issue, except with Python 3.12

```
return _lambda.LayerVersion(
            self,
            "CommonPythonLambdaLayer",
            code=_lambda.Code.from_asset(
                build_dir,
                bundling=BundlingOptions(
                    image=_lambda.Runtime.PYTHON_3_12.bundling_image,
                    command=[
                        "bash",
                        "-c",
                        "pip install --no-cache -r requirements.txt -t /asset-output/python && cp -au . /asset-output/python",
                    ],
                    platform="linux/arm64",
                ),
            ),
            compatible_architectures=[_lambda.Architecture.ARM_64],
            compatible_runtimes=[_lambda.Runtime.PYTHON_3_12],
        )
```

The layer bundles some custom code and pydantic but I am receiving the following error whilst importing pydantic using the layer:
`"errorMessage": "Unable to import module 'lambda_function': No module named 'pydantic_core._pydantic_core'"
`
Whilst inspecting the contents, although my function uses ARM, and I specified it everywhere the pydantic module installed is x86_64: `_pydantic_core.cpython-312-x86_64-linux-gnu.so`

I am using CDK pipelines, and I can see CodeBuild is using Image `aws/codebuild/standard:7.0` , which is essentially Ubuntu, is there something obvious I am missing out?

## Comment 73 by user37 (2024-02-09)

for anyone using windows I was able to solve this with the following command in powershell
`pip install pydantic==2.6.1 --only-binary=:all: --upgrade --platform manylinux2014_x86_64 --implementation cp --python-version <python_runtime_version>
`

## Comment 74 by user38 (2024-02-09)

> for anyone using windows I was able to solve this with the following command in powershell `pip install pydantic==2.6.1 --only-binary=:all: --upgrade --platform manylinux2014_x86_64 --implementation cp --python-version <python_runtime_version> `

You rock, this worked for me. Python 3.12 runtime on Lambda, architecture x86_64. I only had to reinstall this one dependency too, everything else worked fine with "defaults".

## Comment 75 by user39 (2024-02-11)

@user38 Was that as part of an openai API deployment? 

## Comment 76 by user38 (2024-02-11)

> @user38 Was that as part of an openai API deployment? 

Nope, FastAPI + motor + Beanie

Good luck resolving your issue!

## Comment 77 by user39 (2024-02-11)

Finally got it working with Amplify.
Amplify (or pipenv) had apparently cached a non-native version of pydantic when I first set it up. Deleting the old lambda, and starting a fresh one worked once I had added a handcrafted lambda layer using...

```
 pip install --platform manylinux2014_x86_64 --target=python --implementation cp --python-version 3.10 --only-binary=:all: --upgrade openai
```

...on  a linux box, zipping the content as per [https://docs.aws.amazon.com/lambda/latest/dg/python-package.html#python-package-native-libraries](https://docs.aws.amazon.com/lambda/latest/dg/python-package.html#python-package-native-libraries) and uploading it to AWS via the lambda layer console.
The lambda in Amplify was then updated to use that lambda layer (via its ARN).

## Comment 78 by user40 (2024-02-16)

Use this configuration if you're using **MacOS** and **Serverless Framework**

Reference: [AWS Lambda Docs](https://docs.aws.amazon.com/lambda/latest/dg/python-package.html#python-package-native-libraries)

```yaml
custom:
  pythonRequirements:
      useStaticCache: false
      useDownloadCache: false
      pipCmdExtraArgs:
        - "--platform manylinux2014_x86_64"
        - "--implementation cp" 
        - "--python-version 3.11"
        - "--only-binary=:all:"
        - "--upgrade"
```
The big issue is that if you don't set `useStaticCache: false` and `useDownloadCache: false`, `Serverless` goes ahead and grabs MacOS cache files by default. So, when you deploy, you end up with binaries tailored for `darwin` instead of `x86_64`. Look at the pic below, you'll see the `.so` file having the `.darwin` tag.

<img width="353" alt="Screenshot 2024-02-16 at 14 43 23" src="https://github.com/pydantic/pydantic/assets/28092511/5aabd4fb-981f-4ffc-87e1-250c35455558">

## Comment 79 by user41 (2024-02-27)

Facing the issue even though I'm using arm locally on my mac and configure as such on Lambda

## Comment 80 by user4 (2024-02-27)

To debug this issue: try checking the contents of the `pydantic-core` install on lambda. 

***Run the following code checks on startup of your lambda, before the import fails***:

1. Check the contents of the installed `pydantic-core` package. Are the compiled library and its type stubs both present?

   ```python
   >>> from importlib.metadata import files
   >>> [file for file in files('pydantic-core') if file.name.startswith('_pydantic_core')]
   [PackagePath('pydantic_core/_pydantic_core.pyi'), PackagePath('pydantic_core/_pydantic_core.cpython-312-x86_64-linux-gnu.so')]
   ```
   
   You should expect to see two files like those printed above. The compile library file will be a `.so` or `.pyd` with a name that varies according to the OS and Python version.

2. Check that your lambda's Python version is compatible with the compiled library version found above.

   ```python
   >>> import sysconfig
   >>> sysconfig.get_config_var("EXT_SUFFIX")
   '.cpython-312-x86_64-linux-gnu.so'
   ```

   You should expect to see the same suffix here as the compiled library, for example here we see this suffix `.cpython-312-x86_64-linux-gnu.so` indeed matches `_pydantic_core.cpython-312-x86_64-linux-gnu.so`.

***If these two checks do not match, your build steps have not installed the correct native code for your lambda's target platform.*** You should adjust your build steps to change the version of the installed library which gets installed.

Most likely errors:

- Your OS or CPU architecture is mismatched (e.g. `darwin` vs `x86_64-linux-gnu`). Try passing correct `--platform` argument to `pip install` when installing your lambda dependencies, or [build inside a linux docker container for the correct platform](https://github.com/pydantic/pydantic/issues/6557#issuecomment-1699456562).

   Possible platforms at the moment are probably `--platform manylinux2014_x86_64` or `--platform manylinux2014_aarch64`, but these may change with a future Pydantic major release.
   
- Your Python version is mismatched (e.g. `cpython-310` vs `cpython-312`). Try passing correct `--python-version` argument to `pip install`, or otherwise change the Python version used on your build.

## Comment 81 by user42 (2024-03-09)

> To debug this issue: try checking the contents of the `pydantic-core` install on lambda.
> 
> _**Run the following code checks on startup of your lambda, before the import fails**_:
> 
> 1. Check the contents of the installed `pydantic-core` package. Are the compiled library and its type stubs both present?
>    ```python
>    >>> from importlib.metadata import files
>    >>> [file for file in files('pydantic-core') if file.name.startswith('_pydantic_core')]
>    [PackagePath('pydantic_core/_pydantic_core.pyi'), PackagePath('pydantic_core/_pydantic_core.cpython-312-x86_64-linux-gnu.so')]
>    ```
>    
>    
>        
>          
>        
>    
>          
>        
>    
>        
>      
>    You should expect to see two files like those printed above. The compile library file will be a `.so` or `.pyd` with a name that varies according to the OS and Python version.
> 2. Check that your lambda's Python version is compatible with the compiled library version found above.
>    ```python
>    >>> import sysconfig
>    >>> sysconfig.get_config_var("EXT_SUFFIX")
>    '.cpython-312-x86_64-linux-gnu.so'
>    ```
>    
>    
>        
>          
>        
>    
>          
>        
>    
>        
>      
>    You should expect to see the same suffix here as the compiled library, for example here we see this suffix `.cpython-312-x86_64-linux-gnu.so` indeed matches `_pydantic_core.cpython-312-x86_64-linux-gnu.so`.
> 
> _**If these two checks do not match, your build steps have not installed the correct native code for your lambda's target platform.**_ You should adjust your build steps to change the version of the installed library which gets installed.
> 
> Most likely errors:
> 
> * Your OS or CPU architecture is mismatched (e.g. `darwin` vs `x86_64-linux-gnu`). Try passing correct `--platform` argument to `pip install` when installing your lambda dependencies, or [build inside a linux docker container for the correct platform](https://github.com/pydantic/pydantic/issues/6557#issuecomment-1699456562).
>   Possible platforms at the moment are probably `--platform manylinux2014_x86_64` or `--platform manylinux2014_aarch64`, but these may change with a future Pydantic major release.
> * Your Python version is mismatched (e.g. `cpython-310` vs `cpython-312`). Try passing correct `--python-version` argument to `pip install`, or otherwise change the Python version used on your build.

Thanks @user4. This helped us troubleshoot our issue!

## Comment 82 by user43 (2024-03-12)

I had the same error in the AWS Lambda.
Solution: It worked when I changed the **_runtime to python3.10_** on the lambda function. 
:heart: 

## Comment 83 by user44 (2024-03-15)

> Use this configuration if you're using **MacOS** and **Serverless Framework**
> 
> Reference: [AWS Lambda Docs](https://docs.aws.amazon.com/lambda/latest/dg/python-package.html#python-package-native-libraries)
> 
> ```yaml
> custom:
>   pythonRequirements:
>       useStaticCache: false
>       useDownloadCache: false
>       pipCmdExtraArgs:
>         - "--platform manylinux2014_x86_64"
>         - "--implementation cp" 
>         - "--python-version 3.11"
>         - "--only-binary=:all:"
>         - "--upgrade"
> ```
> 
> The big issue is that if you don't set `useStaticCache: false` and `useDownloadCache: false`, `Serverless` goes ahead and grabs MacOS cache files by default. So, when you deploy, you end up with binaries tailored for `darwin` instead of `x86_64`. Look at the pic below, you'll see the `.so` file having the `.darwin` tag.
> 
> <img alt="Screenshot 2024-02-16 at 14 43 23" width="353" src="https://private-user-images.githubusercontent.com/28092511/305440485-5aabd4fb-981f-4ffc-87e1-250c35455558.png?jwt=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJnaXRodWIuY29tIiwiYXVkIjoicmF3LmdpdGh1YnVzZXJjb250ZW50LmNvbSIsImtleSI6ImtleTUiLCJleHAiOjE3MTA1Mjc4MzcsIm5iZiI6MTcxMDUyNzUzNywicGF0aCI6Ii8yODA5MjUxMS8zMDU0NDA0ODUtNWFhYmQ0ZmItOTgxZi00ZmZjLTg3ZTEtMjUwYzM1NDU1NTU4LnBuZz9YLUFtei1BbGdvcml0aG09QVdTNC1ITUFDLVNIQTI1NiZYLUFtei1DcmVkZW50aWFsPUFLSUFWQ09EWUxTQTUzUFFLNFpBJTJGMjAyNDAzMTUlMkZ1cy1lYXN0LTElMkZzMyUyRmF3czRfcmVxdWVzdCZYLUFtei1EYXRlPTIwMjQwMzE1VDE4MzIxN1omWC1BbXotRXhwaXJlcz0zMDAmWC1BbXotU2lnbmF0dXJlPTVkNDBlZjhmMWIwZGRjNWYzZWZhOTJhZjYzMTY2MmQ3ZWI0Zjk5MDliZTczZDljZTkwNWM2NGYwNDcwMWQ1OTMmWC1BbXotU2lnbmVkSGVhZGVycz1ob3N0JmFjdG9yX2lkPTAma2V5X2lkPTAmcmVwb19pZD0wIn0.pq6xJD3vNxlfdgaiYoju3BqpUp7a_Cy_bkLfWTjZA0M">

This actually helped Thank you

## Comment 84 by user45 (2024-03-25)

> > Just noticed that Amazon has documentation on this which recommends passing the `--platform` flag to `pip`: https://docs.aws.amazon.com/lambda/latest/dg/python-package.html#python-package-native-libraries
> > (This is the alternative to using pip in docker [which I suggested above](https://github.com/pydantic/pydantic/issues/6557#issuecomment-1699456562).)
> 
> This solution work out for me, thank you for this reference 😊.
> 
> fastapi==0.104.1 pydantic==2.5.2

plus

```
custom:
  pythonRequirements:
      useStaticCache: false
      useDownloadCache: false
      pipCmdExtraArgs:
        - "--platform manylinux2014_x86_64"
        - "--implementation cp" 
        - "--python-version 3.11"
        - "--only-binary=:all:"
        - "--upgrade"
```

this is what worked for me on Mac M1

## Comment 85 by user46 (2024-03-28)

Posting here in case anyone has any suggestions for AWS Glue 4.0

## Comment 86 by user47 (2024-04-04)

> Finally got it working with Amplify. Amplify (or pipenv) had apparently cached a non-native version of pydantic when I first set it up. Deleting the old lambda, and starting a fresh one worked once I had added a handcrafted lambda layer using...
> 
> ```
>  pip install --platform manylinux2014_x86_64 --target=python --implementation cp --python-version 3.10 --only-binary=:all: --upgrade openai
> ```
> 
> ...on a linux box, zipping the content as per https://docs.aws.amazon.com/lambda/latest/dg/python-package.html#python-package-native-libraries and uploading it to AWS via the lambda layer console. The lambda in Amplify was then updated to use that lambda layer (via its ARN).

Oh yeah! You nailed it! Thank you so much! it works for openai now!!!

## Comment 87 by user48 (2024-04-29)

I am still facing the error when dealing with Lambda. Upgrading nd downgrading runtime did not help. Any other suggestions?

## Comment 88 by user49 (2024-05-10)

This worked for me: 
https://stackoverflow.com/questions/77354288/no-module-named-pydantic-core-pydantic-core-server-for-python-serverless-on-a

## Comment 89 by user50 (2024-05-23)

this helped for me:
pip install -r requirements.txt --only-binary=:all: --upgrade --platform manylinux2014_x86_64 --implementation cp --python-version 3.9 --target venv/Lib/site-packages

custom:
  pythonRequirements:
      useStaticCache: false
      useDownloadCache: false
      pipCmdExtraArgs:
        - "--platform manylinux2014_x86_64"
        - "--implementation cp" 
        - "--python-version 3.9"
        - "--only-binary=:all:"
        - "--upgrade"
        
        also here is my requirements for fastapi + mangum + aws lambda + s3:
annotated-types==0.7.0
anyio==4.3.0
boto3==1.34.111
botocore==1.34.111
certifi==2024.2.2
charset-normalizer==3.3.2
click==8.1.7
colorama==0.4.6
dnspython==2.6.1
email_validator==2.1.1
exceptiongroup==1.2.1
fastapi==0.111.0
fastapi-cli==0.0.4
h11==0.14.0
httpcore==1.0.5
httptools==0.6.1
httpx==0.27.0
idna==3.7
Jinja2==3.1.4
jmespath==1.0.1
mangum==0.17.0
markdown-it-py==3.0.0
MarkupSafe==2.1.5
mdurl==0.1.2
orjson==3.10.3
pydantic==2.6.1
pydantic_core==2.16.2
Pygments==2.18.0
python-dateutil==2.9.0.post0
python-dotenv==1.0.1
python-multipart==0.0.9
PyYAML==6.0.1
requests==2.32.2
rich==13.7.1
s3transfer==0.10.1
shellingham==1.5.4
six==1.16.0
sniffio==1.3.1
starlette==0.37.2
typer==0.12.3
typing_extensions==4.11.0
ujson==5.10.0
urllib3==1.26.18
uvicorn==0.29.0
watchfiles==0.21.0
websockets==12.0

## Comment 90 by user51 (2024-05-26)

> Use this configuration if you're using **MacOS** and **Serverless Framework**
> 
> Reference: [AWS Lambda Docs](https://docs.aws.amazon.com/lambda/latest/dg/python-package.html#python-package-native-libraries)
> 
> ```yaml
> custom:
>   pythonRequirements:
>       useStaticCache: false
>       useDownloadCache: false
>       pipCmdExtraArgs:
>         - "--platform manylinux2014_x86_64"
>         - "--implementation cp" 
>         - "--python-version 3.11"
>         - "--only-binary=:all:"
>         - "--upgrade"
> ```
> 
> The big issue is that if you don't set `useStaticCache: false` and `useDownloadCache: false`, `Serverless` goes ahead and grabs MacOS cache files by default. So, when you deploy, you end up with binaries tailored for `darwin` instead of `x86_64`. Look at the pic below, you'll see the `.so` file having the `.darwin` tag.
> 
> <img alt="Screenshot 2024-02-16 at 14 43 23" width="353" src="https://private-user-images.githubusercontent.com/28092511/305440485-5aabd4fb-981f-4ffc-87e1-250c35455558.png?jwt=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJnaXRodWIuY29tIiwiYXVkIjoicmF3LmdpdGh1YnVzZXJjb250ZW50LmNvbSIsImtleSI6ImtleTUiLCJleHAiOjE3MTY3MTc0MTUsIm5iZiI6MTcxNjcxNzExNSwicGF0aCI6Ii8yODA5MjUxMS8zMDU0NDA0ODUtNWFhYmQ0ZmItOTgxZi00ZmZjLTg3ZTEtMjUwYzM1NDU1NTU4LnBuZz9YLUFtei1BbGdvcml0aG09QVdTNC1ITUFDLVNIQTI1NiZYLUFtei1DcmVkZW50aWFsPUFLSUFWQ09EWUxTQTUzUFFLNFpBJTJGMjAyNDA1MjYlMkZ1cy1lYXN0LTElMkZzMyUyRmF3czRfcmVxdWVzdCZYLUFtei1EYXRlPTIwMjQwNTI2VDA5NTE1NVomWC1BbXotRXhwaXJlcz0zMDAmWC1BbXotU2lnbmF0dXJlPTk0NGIxY2RjZGFlYjRiZmE2NjkwYTdlMTdmNzBmOGNlZjUwNmUyZGJhZjhhNmU0NGI1NmViYzFkNjUzOWYxMWUmWC1BbXotU2lnbmVkSGVhZGVycz1ob3N0JmFjdG9yX2lkPTAma2V5X2lkPTAmcmVwb19pZD0wIn0.ZXCaUTallXeqwrA49p69nWyvJLO7tB0BeYOrqfDlMn4">

excellent , it's working on macOS (silicon chip) ❤️ -> https://github.com/code4mk/aws-lambda-serverless-fastapi

## Comment 91 by user52 (2024-06-02)

> for anyone using windows I was able to solve this with the following command in powershell `pip install pydantic==2.6.1 --only-binary=:all: --upgrade --platform manylinux2014_x86_64 --implementation cp --python-version <python_runtime_version> `

This _almost_ worked for my issue! My dev machine is windows running x86_64, as is my target lambda layer and lambdas. This got rid of the error, but I was having a really weird quiet version mismatch or something similar that cause a very simple example to always fail validation. My pipeline consists of a powershell script that packs up my venv site-packages and uploads it as a new layer version using the aws cli

I ended up running the following in my venv site packages folder, and then reuploading the layer

pip install pydantic --platform manylinux_2_34 --target "./" --only-binary=:all: --upgrade

as lambda 3.12 environments run Amazon Linux 2023, which uses glibc 2.34

## Comment 92 by user53 (2024-08-02)

This worked for me:


frameworkVersion: "3"
plugins:

serverless-python-requirements
provider:
name: aws
runtime: python3.11
architecture: x86_64 //arm64 does not work with pedantic_core:latest at the moment
pythonRequirements:
dockerizePip: true
dockerRunCmdExtraArgs: [ '--platform', 'linux' ]
dockerImage: public.ecr.aws/sam/build-python3.11:latest
useStaticCache: true
useDownloadCache: true
slim: true
slimPatternsAppendDefaults: false
slimPatterns:
"**/*.py[c|o]"
"**/pycache*"
layer:
name: ${self:service}-layer-deployment-${self:custom.stage}
description: Python requirements lambda layer
compatibleRuntimes:
python3.11

## Comment 93 by user54 (2024-08-13)

FYI Had this issue. The reason was that we were not pinning the python version in our build script for creating the zip file. Once we set that to 3.11 it worked.

## Comment 94 by user55 (2024-10-09)

If you are on this thread because you ran into this issue and then you did all of the recommendations and fixes including:

- installing packages using this command: **pip install --platform manylinux2014_aarch64 --target=./ --implementation cp --python-version 3.11 --only-binary=:all: --upgrade pydantic==2.8.2**
- checking the python version and architecture version with this link: https://docs.pydantic.dev/latest/integrations/aws_lambda/#no-module-named-pydantic_core_pydantic_core

and you are STILL getting the unable to import error. Delete your Lambda layer or remove the packages from your layer and reinstall/redeploy pydantic the correct way. There is some sort of caching that occurs in Lambdas and their layers and this was the only thing that worked for me.

## Comment 95 by user56 (2024-10-21)

I'm still having issues with this. Anyone got a workaround?

## Comment 96 by user52 (2024-10-21)

The issue likely stems from a target platform mismatch. Research the actual
architecture your target lambda version is using, and use pydantic built
for that architecture

On Mon, Oct 21, 2024, 4:53 PM Dianne ***@***.***> wrote:

> I'm still having issues with this. Anyone got a workaround?
>
> —
> Reply to this email directly, view it on GitHub
> <https://github.com/pydantic/pydantic/issues/6557#issuecomment-2427811045>,
> or unsubscribe
> <https://github.com/notifications/unsubscribe-auth/ALIWLXTASZJ4KL3IK2ZAVGDZ4VZURAVCNFSM6AAAAAA2EYYNX2VHI2DSMVQWIX3LMV43OSLTON2WKQ3PNVWWK3TUHMZDIMRXHAYTCMBUGU>
> .
> You are receiving this because you commented.Message ID:
> ***@***.***>
>

## Comment 97 by user57 (2024-11-08)

Using the serverless framework, my issue was that the Lambda didn't have enough space to unzip the libs, following the docs:
```
try:
  import unzip_requirements
except ImportError:
  pass
```
But as if an exception occurs, it just `pass` I couldn't see the real problem, so I changed this import block to     
```
try:
  import unzip_requirements
except ImportError:
  print(traceback.format_exc())
  pass
```
Then I could see the lambda error:
`No space left on device`

So, to fix it, I increased the `ephemeralStorageSize`, which allows the unzip the work properly BUT it also increases the lambda cost

## Comment 98 by user58 (2024-11-20)

If your Lambda function uses the x86_64 instruction set architecture, run the following command to install a compatible wheel in your directory. Replace with the version of the Python runtime you are using. pip installpackage--python 3.x

pip install \
--platform manylinux2014_x86_64 \
--target=package \
--implementation cp \
--python-version 3.x \
--only-binary=:all: --upgrade \
<package_name>


https://docs.aws.amazon.com/lambda/latest/dg/python-package.html#python-package-native-libraries
This worked for me. 👍 

## Comment 99 by user59 (2025-01-07)

Which FastApi we can use? I have the same error if I update more than `0.99.`0 version

## Comment 100 by user60 (2025-01-24)

When i use this
pip install pydantic-core --platform manylinux2014_x86_64 -t . --only-binary=:all:

then its resolve the error for me but error occuring in the
{"errorMessage": "Unable to import module 'video_processor': No module named 'openai'", "errorType": "Runtime.ImportModuleError", "requestId": "", "stackTrace": []}

## Comment 101 by user61 (2025-01-31)

Hello Everyone,

I'm Using FastAPI in AWS Lambda till yesterday I didn't get any Issues all of a sudden Started getting  **No Module named pydantic_core** , But I can see the module in the **/opt/python/lib/python3.11/site-packages** Folder in the Lambda, It is Better if FastAPI provides which are the suitable versions of Pydantic or Pydantic Core or any Other dependencies for seamless Integration of FastAPI with AWS Lambda.

**[ERROR] Runtime.ImportModuleError: Unable to import module 'src/api/main': No module named 'pydantic_core._pydantic_core'**

## Comment 102 by user62 (2025-02-06)

If you have this issue and you've verified that the architecture is the same:

- Check if you're installing on an image using musl libc instead of glibc (what AWS Lambda with x86_64 uses). 
- For example, the image node:lts-alpine uses musl instead of glibc. 
This is described and called out here: https://hub.docker.com/_/node?tab=description&name=lts-alpine&page=1

`node:<version>-alpine`

> This image is based on the popular [Alpine Linux project⁠](https://alpinelinux.org/), available in [the alpine official image](https://hub.docker.com/_/alpine). Alpine Linux is much smaller than most distribution base images (~5MB), and thus leads to much slimmer images in general.
> 
> This variant is useful when final image size being as small as possible is your primary concern. **The main caveat to note is that it does use [musl libc⁠](https://musl.libc.org/) instead of [glibc and friends⁠](https://www.etalabs.net/compare_libcs.html), so software will often run into issues depending on the depth of their libc requirements/assumptions.**

## Comment 103 by user63 (2025-02-09)

@user4 's solution was the only one that worked 

I initially tried a lot of combinations with having my lambda run on x86 , I tried using docker and downloading x86 specific files , did not work , then tried using my linux machine and running the lambda, did not work 
Finally came back to my m2 mac and tried this and it worked 
Almost spent 6-8 hours on this 

## Comment 104 by user64 (2025-07-19)

> If you are on this thread because you ran into this issue and then you did all of the recommendations and fixes including:
> 
> * installing packages using this command: **pip install --platform manylinux2014_aarch64 --target=./ --implementation cp --python-version 3.11 --only-binary=:all: --upgrade pydantic==2.8.2**
> * checking the python version and architecture version with this link: https://docs.pydantic.dev/latest/integrations/aws_lambda/#no-module-named-pydantic_core_pydantic_core
> 
> and you are STILL getting the unable to import error. Delete your Lambda layer or remove the packages from your layer and reinstall/redeploy pydantic the correct way. There is some sort of caching that occurs in Lambdas and their layers and this was the only thing that worked for me.

This worked for me. x86_64 architecture, python 3.11.

## Comment 105 by user65 (2025-08-05)

Another solution to the problem but CDK / docker image:

I have an ECS worker deployed on fargate with CDK as a docker container, I forgot to add `.venv` to `.dockerignore` [recommended here](https://docs.astral.sh/uv/guides/integration/docker/#installing-a-project)

> It is best practice to add .venv to a [.dockerignore file](https://docs.docker.com/build/concepts/context/#dockerignore-files) in your repository to prevent it from being included in image builds. The project virtual environment is dependent on your local platform and should be created from scratch in the image.

Because I deployed it locally and not from CI, I added my local darwin installed dependencies to the docker image.

## Comment 106 by user66 (2025-11-11)

Its 2025, and I still can't get pydantic to run on AWS Lambda's on Python 3.12