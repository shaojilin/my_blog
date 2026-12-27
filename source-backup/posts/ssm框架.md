---
title: SSM框架
date: 2024-04-05T13:06:26.699Z
permalink: /2024/04/05/categories/ssm框架/
---

<!-- 正文由已发布页面 article-container 还原，原始 Markdown 若找回请替换 -->

<h1 id="一、什么是SSM框架？"><a href="#一、什么是SSM框架？" class="headerlink" title="一、什么是SSM框架？"></a>一、什么是SSM框架？</h1><p>SSM框架是spring、spring MVC 、和mybatis框架的整合，是标准的MVC模式。标准的SSM框架有四层，分别是dao层（mapper），service层，controller层和View层。使用spring实现业务对象管理，使用spring MVC负责请求的转发和视图管理，mybatis作为数据对象的持久化引擎。</p>
<p><strong>1）持久层：dao层（mapper）层</strong> 作用：主要是做数据持久层的工作，负责与<a target="_blank" rel="noopener" href="https://cloud.tencent.com/solution/database?from=10680">数据库</a>进行联络的一些任务都封装在此。</p>
<ul>
<li>Dao层首先设计的是接口，然后再Spring的配置文件中定义接口的实现类。</li>
<li>然后可以在模块中进行接口的调用来进行数据业务的处理。（不在关心接口的实现类是哪个类）</li>
<li>数据源的配置以及有关数据库连接的参数都在Spring的配置文件中进行配置。</li>
</ul>
<p><strong>2）业务层：Service层</strong> 作用：Service层主要负责业务模块的逻辑应用设计。</p>
<ul>
<li>先设计接口然后再设计实类，然后再在Spring的配置文件中配置其实现的关联。（业务逻辑层的实现具体要调用到自己已经定义好的Dao的接口上）这样就可以在应用中调用Service接口来进行业务处理。</li>
<li>建立好Dao之后再建立service层，service层又要在controller层之下，因为既要调用Dao层的接口又要提供接口给controller层。每个模型都有一个service接口，每个接口分别封装各自的业务处理的方法。</li>
</ul>
<p><strong>3）表现层：Controller层（Handler层）</strong> 作用：负责具体的业务模块流程的控制。</p>
<ul>
<li>配置也同样是在Spring的配置文件里面进行，</li>
<li>调用Service层提供的接口来控制业务流程。</li>
<li>业务流程的不同会有不同的控制器，在具体的开发中可以将我们的流程进行抽象的归纳，设计出可以重复利用的子单元流程模块。</li>
</ul>
<p><strong>4）View层</strong> 作用：主要和控制层紧密结合，主要负责前台jsp页面的表示。</p>
<p><img src="D:\MyDocument\Typora\image\image-20221114142933658.png" alt="image-20221114142933658"></p>
</article><div
