---
title: HTTP和RPC的区别
date: 2024-04-05T13:06:26.683Z
permalink: /2024/04/05/categories/HTTP和RPC的区别/
---

<!-- 正文由已发布页面 article-container 还原，原始 Markdown 若找回请替换 -->

<h1 id="HTTP和RPC的区别"><a href="#HTTP和RPC的区别" class="headerlink" title="HTTP和RPC的区别"></a>HTTP和RPC的区别</h1><p><strong>RPC（即Remote Procedure Call，远程过程调用）和HTTP（HyperText Transfer Protocol，超文本传输协议）</strong>，两者前者是一种方法，后者则是一种协议。两者都常用于实现服务，在这个层面最本质的区别是RPC服务主要工作在TCP协议之上（也可以在HTTP协议），而HTTP服务工作在HTTP协议之上。由于HTTP协议基于TCP协议，所以RPC服务天然比HTTP更轻量，效率更胜一筹。</p>
<p>两者都是基于网络实现的，从这一点上，都是基于<strong>Client&#x2F;Server架构</strong>。</p>
<h3 id="RPC（Remote-Procedure-Call）服务"><a href="#RPC（Remote-Procedure-Call）服务" class="headerlink" title="RPC（Remote Procedure Call）服务"></a>RPC（Remote Procedure Call）服务</h3><p>RPC服务基本架构包含了四个核心的组件，分别是<code>Client</code>,<code>Server</code>,<code>Clent Stub</code>以及<code>Server Stub</code>。 </p>
<p><img src="D:\MyDocument\Typora\image\1620.png" alt="img"></p>
<p> <strong>Client （客户端）</strong>：服务调用方。 <strong>Server（服务端）</strong>：服务提供方。 <strong>Client Stub（客户端存根）</strong>：存放服务端的地址消息，负责将客户端的请求参数打包成网络消息，然后通过网络发送给服务提供方。 <strong>Server Stub（服务端存根）</strong>：接收客户端发送的消息，再将客户端请求参数打包成网络消息，然后通过网络远程发送给服务方。</p>
<p>RPC效率优势明显，在实际开发中，客户端和服务端在技术方案中约定客户端的调用参数和服务端的返回参数之后就可以各自开发，任何客户端只要按照接口定义的规范发送入参都可以调用该RPC服务，服务端也能按接口定义的规范出参返回计算结果。这样既实现了客户端和服务端之间的解耦，也使得RPC接口可以在多个项目中重复利用。</p>
<p>RPC调用分为同步方式和异步方式。同步调用即客户端等待调用完成并返回结果；异步调用即客户端不等待调用执行完成返回结果，变成单向调用或者通过回调函数等待接收到返回结果的通知。</p>
<h4 id="流行的RPC框架"><a href="#流行的RPC框架" class="headerlink" title="流行的RPC框架"></a>流行的RPC框架</h4><blockquote>
<p> 目前流行的RPC框架有很多，下面介绍常见的三种。</p>
</blockquote>
<ol>
<li><code>gRPC</code>：gRPC是Google公布的开源项目，基于HTTP2.0协议，并支持常见的众多编程语言。HTTP 2.0协议是基于二进制的HTTP协议的升级版本，gRPC底层使用了Netty框架。</li>
<li><code>Thrift</code>：Thrift是Facebook的一个开源项目，主要是一个跨语言的服务开发框架。它有一个代码生成器来对它所定义的IDL文件自动生成服务代码框架。Thrift对于底层的RPC通讯都是透明的，用户只需要对其进行二次开发即可，省去了一系列重复的前置基础开发工作。</li>
<li><code>Dubbo</code>：Dubbo是阿里集团开源的一个极为出名的RPC框架，在很多互联网公司和企业应用中广泛使用。协议和序列化框架都可以插拔是及其鲜明的特色。</li>
</ol>
<h3 id="HTTP服务"><a href="#HTTP服务" class="headerlink" title="HTTP服务"></a>HTTP服务</h3><blockquote>
<p> 通过HTTP URL调用的服务，浏览器访问本质上也算HTTP服务，不同的是需要客户端浏览器渲染服务端返回的结果。</p>
</blockquote>
<p>HTTP服务开发即开发ERESTful风格的服务接口。在接口不多、系统之间交互较少的情况下，是一种信息传递的常用通信手段。HTTP接口的优点是简单、直接、开发方便，利用现成的HTTP协议进行传输。在服务开发的时候，约定一个接口文档，严格定义输入和输出，明确每一个接口的请求方法和需要的请求参数及其格式。</p>
<p>在内部子系统较多、接口较多的情况下，RPC框架的好处就凸显出现了，首先是长连接，不必每次通信都要像HTTP那样三次握手，减少了网络开销；其次是RPC框架一般都有<a target="_blank" rel="noopener" href="https://cloud.tencent.com/product/tse?from=10680">注册中心</a>，有丰富的监控发布方法；RPC接口的发布、下线、动态扩展等对调用方是无感知的、统一化的操作。</p>
<h4 id="Restful"><a href="#Restful" class="headerlink" title="Restful"></a>Restful</h4><p><strong>Restful web service</strong>是一种常见的rest应用，统一用于命名遵循rest风格的web服务。Restful服务是一种ROA（Resource-Oriented Architecture，面向资源的架构）。举一个例子就可以理解了：</p>
<p>Restful出现之前的HTTP接口：</p>
<figure class="highlight javascript"><table><tr><td class="gutter"><pre><span class="line">1</span><br><span class="line">2</span><br><span class="line">3</span><br><span class="line">4</span><br></pre></td><td class="code"><pre><span class="line"><span class="attr">http</span>:<span class="comment">//127.0.0.1/user/query   GET  根据用户id查询用户数据</span></span><br><span class="line"><span class="attr">http</span>:<span class="comment">//127.0.0.1/user/save    POST 新增用户</span></span><br><span class="line"><span class="attr">http</span>:<span class="comment">//127.0.0.1/user/update POST 修改用户信息</span></span><br><span class="line"><span class="attr">http</span>:<span class="comment">//127.0.0.1/user/delete  GET/POST 删除用户信息</span></span><br></pre></td></tr></table></figure>

<p>复制</p>
<p>Restful式HTTP接口:</p>
<figure class="highlight javascript"><table><tr><td class="gutter"><pre><span class="line">1</span><br><span class="line">2</span><br><span class="line">3</span><br><span class="line">4</span><br></pre></td><td class="code"><pre><span class="line"><span class="attr">http</span>:<span class="comment">//127.0.0.1/user  GET  根据用户id查询用户数据</span></span><br><span class="line"><span class="attr">http</span>:<span class="comment">//127.0.0.1/user  POST 新增用户</span></span><br><span class="line"><span class="attr">http</span>:<span class="comment">//127.0.0.1/user  PUT 修改用户信息</span></span><br><span class="line"><span class="attr">http</span>:<span class="comment">//127.0.0.1/user  DELETE 删除用户信息</span></span><br></pre></td></tr></table></figure>

<p>复制</p>
<h3 id="RPC接口和HTTP接口的区别与联系"><a href="#RPC接口和HTTP接口的区别与联系" class="headerlink" title="RPC接口和HTTP接口的区别与联系"></a>RPC接口和HTTP接口的区别与联系</h3><p><strong>RPC接口</strong>即相当于调用本地接口一样调用远程服务的接口；<strong>HTTP接口</strong>是基于http协议的post接口和get接口（等等，2.0版本协议子支持更多）。</p>
<h4 id="传输协议"><a href="#传输协议" class="headerlink" title="传输协议"></a>传输协议</h4><ul>
<li>RPC：可以基于TCP协议，也可以基于HTTP协议。</li>
<li>HTTP：基于HTTP协议。</li>
</ul>
<h4 id="传输效率"><a href="#传输效率" class="headerlink" title="传输效率"></a>传输效率</h4><ul>
<li>RPC：使用自定义的TCP协议，可以让请求报文体积更小，或者使用HTTP2.0协议，也可以很好地减少报文体积，提高传输效率。</li>
<li>HTTP：如果时基于HTTP1.1的协议，请求中会包含很多无用的内容；如果是基于HTTP2.0，那么简单地封装一下还是可以作为一个RPC使用的，这时标准RPC框架更多是服务治理。</li>
</ul>
<h4 id="性能消耗"><a href="#性能消耗" class="headerlink" title="性能消耗"></a>性能消耗</h4><ul>
<li>RPC：可以基于thrift实现高效的二进制传输</li>
<li>HTTP：大部分是通过json实现的，字节大小和序列化耗时都比thrift要更消耗性能</li>
</ul>
<h4 id="负载均衡"><a href="#负载均衡" class="headerlink" title="负载均衡"></a><a target="_blank" rel="noopener" href="https://cloud.tencent.com/product/clb?from=10680">负载均衡</a></h4><ul>
<li>RPC：基本都自带了负载均衡策略</li>
<li>HTTP：需要配置Nginx，HAProxy实现</li>
</ul>
<h4 id="服务治理（下游服务新增，重启，下线时如何不影响上游调用者）"><a href="#服务治理（下游服务新增，重启，下线时如何不影响上游调用者）" class="headerlink" title="服务治理（下游服务新增，重启，下线时如何不影响上游调用者）"></a>服务治理（下游服务新增，重启，下线时如何不影响上游调用者）</h4><ul>
<li>RPC：能做到自动通知，不影响上游</li>
<li>HTTP：需要事先通知，修改Nginx&#x2F;HAProxy配置</li>
</ul>
<p><strong>RPC主要用于公司内部服务调用，性能消耗低，传输效率高，服务治理方便</strong>。<strong>HTTP主要用于对外的异构环境，浏览器调用，APP接口调用，第三方接口调用等等。</strong></p>
<h4 id="RPC和HTTP都可以用于实现远程过程调用，如何选择"><a href="#RPC和HTTP都可以用于实现远程过程调用，如何选择" class="headerlink" title="RPC和HTTP都可以用于实现远程过程调用，如何选择"></a>RPC和HTTP都可以用于实现远程过程调用，如何选择</h4><ul>
<li>从<strong>速度</strong>上看，RPC比HTTP更快，虽然底层都是TCP，但是http协议的信息往往比较臃肿，不过可以采用gzip压缩</li>
<li>从<strong>难度</strong>上看，RPC实现较为复杂，http相对简单</li>
<li>从<strong>灵活性</strong>上看，HTTP更胜一筹，因为它不关心实现细节，跨平台，跨语言</li>
</ul>
<p>两者有不同的使用场景：</p>
<ul>
<li>如果对<strong>效率</strong>要求更高，并且开发过程使用<strong>统一的技术栈</strong>，那么RPC还是不错的</li>
<li>如果需要更加<strong>灵活</strong>，<strong>跨语言</strong>、<strong>跨平台</strong>，显然HTTP更合适</li>
</ul>
<p>​	</p>
<blockquote>
<p>再插一句，最近新兴的微服务概念更加强调<strong>独立</strong>、<strong>自治</strong>、<strong>灵活</strong>，而RPC限制较多。因此微服务框架中，一般都会采用HTTP的Restful服务，像在公司内部使用<code>hsf</code>协议，对接外部系统使用微服务。</p>
</blockquote>
</article><div
