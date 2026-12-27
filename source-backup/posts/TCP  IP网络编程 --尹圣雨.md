---
title: tcp/ip 网络编程
date: 2024-04-05T13:06:26.704Z
permalink: /2024/04/05/categories/TCP  IP网络编程 --尹圣雨/
---

<!-- 正文由已发布页面 article-container 还原，原始 Markdown 若找回请替换 -->

<h3 id="TCP-IP网络编程-–尹圣雨"><a href="#TCP-IP网络编程-–尹圣雨" class="headerlink" title="TCP &#x2F; IP网络编程 –尹圣雨"></a>TCP &#x2F; IP网络编程 –尹圣雨</h3><h3 id="习题"><a href="#习题" class="headerlink" title="习题"></a>习题</h3><p>1.5</p>
<ol>
<li><strong>套接字在网络编程中的作用是什么？为何称它为套接字？</strong></li>
</ol>
<p>操作系统提供套接字API的部件，套接字是网络数据传输用的软件设备。因此网络编程也叫套接字编程。</p>
<p>套接字就是连接网络的工具。</p>
<ol start="2">
<li><p><strong>在服务器端创建套接字以后，会依次调用 listen 函数和 accept 函数。请比较二者作用。</strong></p>
<p>调用listen函数将套接字转化为可接受连接状态(监听)，</p>
<p>调用accept函数受理连接请求。在没有连接请求的情况下调用此函数，则不会返回，知道用连接请求为止。</p>
</li>
<li><p><strong>Linux 中，对套接字数据进行 I&#x2F;O 时可以直接使用文件 I&#x2F;O 相关函数；而在 Windows 中则不可以。原因为何？</strong></p>
<p>Linux把套接字也看作是文件，所以可以用文件I&#x2F;O相关函数；而Windows要区分套接字和文件，所以设置了特殊的函数。</p>
</li>
<li><p><strong>创建套接字后一般会给他分配地址，为什么？为了完成地址分配需要调用哪个函数？</strong></p>
<p> 套接字被创建之后，只有为其分配了IP地址和端口号后，客户端才能够通过IP地址及端口号与服务器端建立连接，需要调用 bind 函数来完成地址分配。</p>
</li>
<li><p><strong>底层 I&#x2F;O 函数与 ANSI 标准定义的文件 I&#x2F;O 函数有何区别</strong></p>
</li>
</ol>
<p>4.5</p>
<ol>
<li><p><strong>请你说明 TCP&#x2F;IP 的 4 层协议栈，并说明 TCP 和 UDP 套接字经过的层级结构差异。</strong></p>
<p>TCP&#x2F;IP 的四层协议分为：应用层、TCP&#x2F;UDP 层、IP层、链路层。差异是一个经过 TCP 层，一个经过 UDP 层。</p>
</li>
<li><p><strong>请说出 TCP&#x2F;IP 协议栈中链路层和IP层的作用，并给出二者关系</strong> </p>
<p>链路层是物理链接领域标准化的结果，专门定义网络标准。若两台主机通过网络进行数据交换，则首先要做到的就是进行物理链接。IP层：为了在复杂的网络中传输数据，首先需要考虑路径的选择。关系：链路层负责进行一系列物理连接，而IP层负责选择正确可行的物理路径。</p>
</li>
<li><p><strong>为何需要把 TCP&#x2F;IP 协议栈分成 4 层（或7层）？开放式回答。</strong></p>
<p>分层的好处：①隔层之间是独立的②灵活性好③结构上可以分隔开④易于实现和维护⑤能促进标准化工作。</p>
</li>
<li><p><strong>客户端调用 connect 函数向服务器端发送请求。服务器端调用哪个函数后，客户端可以调用 connect 函数？</strong></p>
</li>
<li><p>服务端调用 listen 函数后，客户端可以调用 connect 函数。因为，服务端调用 listen 函数后，服务端套接字才有能力接受请求连接的信号。</p>
</li>
<li><p><strong>什么时候创建连接请求等待队列？它有何种作用？与 accept 有什么关系？</strong></p>
<p>服务端调用 listen 函数后，accept函数正在处理客户端请求时， 更多的客户端发来了请求连接的数据，此时，就需要创建连接请求等待队列。以便于在accept函数处理完手头的请求之后，按照正确的顺序处理后面正在排队的其他请求。与accept函数的关系：accept函数受理连接请求等待队列中待处理的客户端连接请求。</p>
</li>
<li><p><strong>客户端中为何不需要调用 bind 函数分配地址？如果不调用 bind 函数，那何时、如何向套接字分配IP地址和端口号？</strong></p>
<p>在调用 connect 函数时分配了地址，客户端IP地址和端口在调用 connect 函数时自动分配，无需调用标记的 bind 函数进行分配。</p>
</li>
</ol>
</article><div
