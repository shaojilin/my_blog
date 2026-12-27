---
title: STL源码剖析
date: 2024-04-05T13:06:26.701Z
permalink: /2024/04/05/categories/STL源码剖析/
---

<!-- 正文由已发布页面 article-container 还原，原始 Markdown 若找回请替换 -->

<h2 id="STL源码剖析"><a href="#STL源码剖析" class="headerlink" title="STL源码剖析"></a>STL源码剖析</h2><h4 id="六大组件"><a href="#六大组件" class="headerlink" title="六大组件"></a>六大组件</h4><p>STL提供了六大组件，彼此组合套用协同工作。 </p>
<p><strong>容器(contaioner)：</strong></p>
<p>包含了各种数据结构。<br>例如动态数组(vector)，链表(list)，双端队列(deque)，集合(set)，映射(map)等…</p>
<p>作用是在一块空间内存放数据。</p>
<p>从实现的角度看，STL容器是一种类模板(class template)。</p>
<p><strong>算法(algorithm)：</strong></p>
<p>各种常用的算法，如sort，search，copy，erase，max，min等…</p>
<p>作用是实现对数据的操作。</p>
<p>从实现的角度看，STL算法是一种函数模板(function template)。</p>
<p><strong>迭代器(iterator)：</strong></p>
<p>包含了各种容器存取操作。<br>例如operator*，operator-&gt;，operator++，operator- -等指针操作。</p>
<p>作用是 容器 与 算法 之间的胶合剂。算法通过迭代器存取容器的内容。</p>
<p>从实现的角度看，迭代器是一种将指针操作重载的类模板(class template)。</p>
<p>迭代器共有五种类型已经它们的衍生变化。</p>
<p>所有的容器都附带自己的专属迭代器，因为只有容器设计者才知道如何遍历自己的元素。</p>
<p>原生指针(native pointer)也是一种迭代器。</p>
<p>**仿函数(functor)**：</p>
<p>行为类似函数，可作为算法的某种策略(policy)。</p>
<p>从实现的角度看，仿函数是一种重载了operator()的类(class)或类模板(class template)。</p>
<p>一般 函数指针(指向函数的指针)可视为狭义的仿函数。</p>
<p><strong>适配器(adapter)：</strong></p>
<p>一种用来修饰容器(container)或仿函数(functor)或迭代器(iterator)接口的东西。</p>
<p>改变 容器 接口的称为 容器适配器(container adapter)。</p>
<p>改变 仿函数 接口的称为 仿函数适配器(functor adapter)。</p>
<p>改变 迭代器 接口的称为 迭代器适配器(iterator adapter)。</p>
<p><strong>配接器(allocator)：</strong></p>
<p>负责空间的配置和管理。</p>
<p>从实现的角度来看，配置器是一种实现了 动态空间配置，空间管理，空间释放的类模板(class template).</p>
<p>它们之间的交互关系：</p>
<p><img src="D:\MyDocument\Typora\image\image-20230130151802532.png" alt="image-20230130151802532"></p>
<p>容器(container)通过配置器(allocator)获得数据存储空间。</p>
<p>算法(algorithm)通过迭代器(iterator)存取容器(container)内容。</p>
<p>仿函数(functor)可以协助算法(algorithm)完成不同策略变化。</p>
<p>配接器(adapter)可以修饰或套接仿函数(functor)。</p>
<p> 容器通过空间配置器取得数据存储空间；算法利用迭代器向容器存取数据；仿函数协助算法完成不同的策略；适配器可以用来修改容器、迭代器或仿函数的接口</p>
</article><div
