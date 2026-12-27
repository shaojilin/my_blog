---
title: epoll模型
date: 2024-04-05T13:06:26.680Z
permalink: /2024/04/05/categories/epoll模型/
---

<!-- 正文由已发布页面 article-container 还原，原始 Markdown 若找回请替换 -->

<h1 id="epoll模型"><a href="#epoll模型" class="headerlink" title="epoll模型"></a>epoll模型</h1><h4 id="概念"><a href="#概念" class="headerlink" title="概念"></a>概念</h4><h5 id="epoll-I-O事件通知机制"><a href="#epoll-I-O事件通知机制" class="headerlink" title="epoll I&#x2F;O事件通知机制"></a>epoll I&#x2F;O事件通知机制</h5><ul>
<li>它是实现linux内核多路复用的一种实现方式。</li>
<li>io多路复用是指，在一个操作同时监听多个输出输入源，在其中一个或多个输入输出源可用的时候返回，然后对其进行读写操作</li>
</ul>
<h4 id="什么是I-O"><a href="#什么是I-O" class="headerlink" title="什么是I&#x2F;O"></a>什么是I&#x2F;O</h4><ul>
<li>输出输入的对象可以是文件，网络，进程之间的管道，在Linux中都用文件描述符fd表示</li>
</ul>
<hr>
<h4 id="什么是事件"><a href="#什么是事件" class="headerlink" title="什么是事件"></a>什么是事件</h4><ul>
<li><p>可读事件，当文件描述符关联的内核读缓冲区可读，则触发可读事件。(内核缓冲区非空，有数据可以读取)</p>
</li>
<li><p>可写事件，当文件描述符关联的内核写缓冲区可写，则触发可写事件。<br>(可写：内核缓冲区不满，有空闲空间可以写入）</p>
</li>
</ul>
<hr>
<h4 id="通知机制"><a href="#通知机制" class="headerlink" title="通知机制"></a>通知机制</h4><ul>
<li>通知机制，就是当事件发生的时候，则主动通知，通知机制的反面，就是轮询机制。</li>
</ul>
<hr>
<h4 id="epoll通俗解释"><a href="#epoll通俗解释" class="headerlink" title="epoll通俗解释"></a>epoll通俗解释</h4><ul>
<li>结合以上，epoll解释是一种当文件描述符的内核缓冲区非空的时候，发出可读信号进行通知，当写缓冲区不满的时候，发出可写信号通知的机制</li>
</ul>
<h4 id="epoll的API详解"><a href="#epoll的API详解" class="headerlink" title="epoll的API详解"></a>epoll的API详解</h4><ul>
<li>epoll的核心是3个API，核心数据结构是：1个红黑树和一个链表</li>
</ul>
<p><img src="D:\MyDocument\Typora\image\webp.webp" alt="img"></p>
<p><strong>1. epoll_create()</strong></p>
<p>功能：创建句柄epollfd。</p>
<p>内核准备数据结构：1个Map(就那个红黑树) 和 1个List(就那个链表)</p>
<p><strong>2. epoll_ctl(epollfd, my_events)</strong></p>
<p>功能：注册我关心的事件(fd, 可读&#x2F;可写)。</p>
<p>内核把事件写入Map，方便快速查找。</p>
<p>当某个fd发生IO事件时，内核到Map中查找my_events，复制到List。</p>
<p><strong>3. epoll_wait(epollfd, ready_events)</strong></p>
<p>功能：返回就绪事件。</p>
<p>copy一份List返回到用户态。</p>
<p><strong>1. int epoll_create(int size);</strong></p>
<ul>
<li><p>创建一个epoll的句柄，size用来告诉内核这个监听的数目一共有多大，这个参数不同于select()中的第一个参数，给出最大监听的fd+1的值，<code>参数size并不是限制了epoll所能监听的描述符最大个数，只是对内核初始分配内部数据结构的一个建议注意，只是告诉内核这个 epoll对象会处理的事件大致数目，而不是能够处理的事件的最大个数。在 Linux最新的一些内核版本的实现中，这个 size参数没有任何意义。</code></p>
</li>
<li><p>当创建好epoll句柄后，它就会占用一个fd值，在linux下如果查看&#x2F;proc&#x2F;进程id&#x2F;fd&#x2F;，是能够看到这个fd的，所以在使用完epoll后，必须调用close()关闭，否则可能导致fd被耗尽</p>
</li>
<li><p><strong>功能</strong></p>
<ul>
<li>内核会产生一个epoll实力数据结构并返回一个文件描述符，这个特殊的描述符就是epoll实例的句柄，后面的两个接口都以它为中心(即epfd形参)</li>
</ul>
<blockquote>
<p><strong>size参数表示所监视文件描述符的最大值，不过在后来的Linux版本中已经弃用(size不要传0，会报invalid argument)</strong>**</p>
</blockquote>
</li>
</ul>
<ol start="2">
<li><p>int epoll_ctl(int epfd, int op, int fd, struct epoll_event* event)</p>
<ul>
<li><p><strong>功能</strong></p>
<ul>
<li>将被监听的描述符添加到红黑书或从红黑树中删除或者对监听事件进行修改</li>
</ul>
<figure class="highlight cpp"><table><tr><td class="gutter"><pre><span class="line">1</span><br><span class="line">2</span><br><span class="line">3</span><br><span class="line">4</span><br><span class="line">5</span><br><span class="line">6</span><br><span class="line">7</span><br><span class="line">8</span><br><span class="line">9</span><br><span class="line">10</span><br><span class="line">11</span><br></pre></td><td class="code"><pre><span class="line"><span class="keyword">typedef</span> <span class="keyword">union</span> <span class="title class_">epoll_data</span> &#123;</span><br><span class="line">    <span class="type">void</span> *ptr; <span class="comment">/* 指向用户自定义数据 */</span></span><br><span class="line">    <span class="type">int</span> fd; <span class="comment">/* 注册的文件描述符 */</span></span><br><span class="line">    <span class="type">uint32_t</span> u32; <span class="comment">/* 32-bit integer */</span></span><br><span class="line">    <span class="type">uint64_t</span> u64; <span class="comment">/* 64-bit integer */</span></span><br><span class="line">&#125; <span class="type">epoll_data_t</span>;</span><br><span class="line"></span><br><span class="line"><span class="keyword">struct</span> <span class="title class_">epoll_event</span> &#123;</span><br><span class="line">    <span class="type">uint32_t</span> events; <span class="comment">/* 描述epoll事件  被监视的文件描述符实际发生的事件*/</span>	</span><br><span class="line">    <span class="type">epoll_data_t</span> data; <span class="comment">/* 见上面的结构体 */</span></span><br><span class="line">&#125;;</span><br></pre></td></tr></table></figure></li>
</ul>
</li>
</ol>
<ul>
<li>对于需要监视的文件描述符集合，epoll_ctl对红黑树进行管理，红黑树中每个成员有由描述符值和多要监控的文件描述符指向的文件表项的引用等组成</li>
<li>op参数类型说明<ul>
<li>EPOLL_CTL_ADD：向interest list添加一个需要监视的描述符</li>
<li>EPOLL_CTL_DEL：从interest list中删除一个描述符</li>
<li>EPOLL_CTL_MOD：修改interest list中一个描述符</li>
</ul>
</li>
</ul>
<hr>
<blockquote>
<ul>
<li><strong>EPOLLIN：描述符处于可读状态</strong></li>
<li><strong>EPOLLOUT：描述符处于可写状态</strong></li>
<li><strong>EPOLLET：将epoll event通知模式设置成edge triggered</strong></li>
<li><strong>EPOLLONESHOT：第一次进行通知，之后不再监测</strong></li>
<li><strong>EPOLLHUP：本端描述符产生一个挂断事件，默认监测事件</strong></li>
<li><strong>EPOLLRDHUP：对端描述符产生一个挂断事件</strong></li>
<li><strong>EPOLLPRI：由带外数据触发</strong></li>
<li><strong>EPOLLERR：描述符产生错误时触发，默认检测事件</strong></li>
</ul>
</blockquote>
<ol start="3">
<li>int epoll_wait(int epfd， struct epoll_event *events， int maxevents， int timeout);</li>
</ol>
<ul>
<li>功能<ul>
<li>阻塞等待注册的事件发生，返回事件的数目，并将触发的事件写入events数组中。</li>
<li>events: 用来记录被触发的events，其大小应该和maxevents一致</li>
<li>maxevents: 返回的events的最大个数</li>
</ul>
</li>
<li>处于ready状态的那些文件描述符会被复制进ready list中，epoll_wait用于向用户进程返回ready list。events和maxevents两个参数描述一个由用户分配的struct epoll event数组，调用返回时，内核将ready list复制到这个数组中，并将实际复制的个数作为返回值。注意，如果ready list比maxevents长，则只能复制前maxevents个成员；反之，则能够完全复制ready list。<br>另外，struct epoll_event结构中的events域在这里的解释是：在被监测的文件描述符上实际发生的事件。</li>
</ul>
<blockquote>
<p>参数timeout描述在函数调用中阻塞时间上限，单位是ms</p>
</blockquote>
<ul>
<li>timeout &#x3D; -1表示调用将一直阻塞，直到有文件描述符进入ready状态或者捕获到信号才返回；</li>
<li>timeout &#x3D; 0用于非阻塞检测是否有描述符处于ready状态，不管结果怎么样，调用都立即返回；</li>
<li>timeout &gt; 0表示调用将最多持续timeout时间，如果期间有检测对象变为ready状态或者捕获到信号则返回，否则直到超时。</li>
</ul>
<hr>
<hr>
<p><strong>1. epoll_create()</strong></p>
<p>功能：创建句柄epollfd。</p>
<p>内核准备数据结构：1个Map(就那个红黑树) 和 1个List(就那个链表)</p>
<p><strong>2. epoll_ctl(epollfd, my_events)</strong></p>
<p>功能：注册我关心的事件(fd, 可读&#x2F;可写)。</p>
<p>内核把事件写入Map，方便快速查找。</p>
<p>当某个fd发生IO事件时，内核到Map中查找my_events，复制到List。</p>
<p><strong>3. epoll_wait(epollfd, ready_events)</strong></p>
<p>功能：返回就绪事件。</p>
<p>copy一份List返回。</p>
<ul>
<li><strong>3个API、2种fd、3件事，揉到一块，用伪码表示。</strong></li>
</ul>
<p><img src="D:\MyDocument\Typora\image\160e80b700832dfctplv-t2oaga2asx-zoom-in-crop-mark4536000.png" alt="img"></p>
<hr>
<h4 id="epoll的两种触发方式"><a href="#epoll的两种触发方式" class="headerlink" title="epoll的两种触发方式"></a>epoll的两种触发方式</h4><ul>
<li>epoll监控多个文件描述符的I&#x2F;O事件。epoll支持边缘触发(edge trigger，ET)或水平触发（level trigger，LT)，通过epoll_wait等待I&#x2F;O事件，如果当前没有可用的事件则阻塞调用线程。</li>
</ul>
<blockquote>
<p>epoll监控多个文件描述符的I&#x2F;O事件。epoll支持边缘触发(edge trigger，ET)或水平触发（level trigger，LT)，通过epoll_wait等待I&#x2F;O事件，如果当前没有可用的事件则阻塞调用线程。</p>
</blockquote>
<hr>
<h5 id="1-水平触发的时机"><a href="#1-水平触发的时机" class="headerlink" title="1. 水平触发的时机"></a>1. 水平触发的时机</h5><ul>
<li>对于读操作，只要缓冲内容不为空，LT模式返回读就绪。</li>
<li>对于写操作，只要缓冲区还不满，LT模式会返回写就绪。</li>
<li>当被监控的文件描述符上有可读写事件发生时，epoll_wait()会通知处理程序去读写。如果这次没有把数据一次性全部读写完(如读写缓冲区太小)，那么下次调用 epoll_wait()时，它还会通知你在上没读写完的文件描述符上继续读写，当然如果你一直不去读写，它会一直通知你。如果系统中有大量你不需要读写的就绪文件描述符，而它们每次都会返回，这样会大大降低处理程序检索自己关心的就绪文件描述符的效率。</li>
</ul>
<h5 id="2-水平触发的时机"><a href="#2-水平触发的时机" class="headerlink" title="2. 水平触发的时机"></a>2. 水平触发的时机</h5><ul>
<li><p>对于读操作</p>
<ol>
<li><p>当缓冲区由不可读变为可读的时候，即缓冲区由空变为不空的时候。</p>
</li>
<li><p>当有新数据到达时，即缓冲区中的待读数据变多的时候。</p>
</li>
<li><p>当缓冲区有数据可读，且应用进程对相应的描述符进行EPOLL_CTL_MOD 修改EPOLLIN事件时。</p>
</li>
</ol>
</li>
<li><p>对于写操作</p>
<ol>
<li><p>当缓冲区由不可写变为可写时。</p>
</li>
<li><p>当有旧数据被发送走，即缓冲区中的内容变少的时候。</p>
</li>
<li><p>当缓冲区有空间可写，且应用进程对相应的描述符进行EPOLL_CTL_MOD 修改EPOLLOUT事件时。</p>
</li>
</ol>
</li>
</ul>
<blockquote>
<p>在ET模式下， 缓冲区从不可读变成可读，会唤醒应用进程，缓冲区数据变少的情况，则不会再唤醒应用进程。</p>
</blockquote>
<p><img src="D:\MyDocument\Typora\image\image-20230103141415067.png"></p>
<ul>
<li><p>举例1:</p>
<ol>
<li><p>读缓冲区刚开始是空的</p>
</li>
<li><p>读缓冲区写入2KB数据</p>
</li>
<li><p>水平触发和边缘触发模式此时都会发出可读信号</p>
</li>
<li><p>收到信号通知后，读取了1KB的数据，读缓冲区还剩余1KB数据</p>
</li>
<li><p>水平触发会再次进行通知，而边缘触发不会再进行通知</p>
</li>
</ol>
</li>
<li><p>举例2：（以脉冲的高低电平为例）</p>
<ul>
<li><p>水平触发：0为无数据，1为有数据。缓冲区有数据则一直为1，则一直触发。</p>
</li>
<li><p>边缘触发发：0为无数据，1为有数据，只要在0变到1的上升沿才触发。</p>
</li>
</ul>
</li>
</ul>
<blockquote>
<p>JDK并没有实现边缘触发，Netty重新实现了epoll机制，采用边缘触发方式；另外像Nginx也采用边缘触发。</p>
</blockquote>
<p>JDK在Linux已经默认使用epoll方式，但是JDK的epoll采用的是水平触发，而Netty重新实现了epoll机制，采用边缘触发方式，netty epoll transport 暴露了更多的nio没有的配置参数，如 TCP_CORK, SO_REUSEADDR等等；另外像Nginx也采用边缘触发。</p>
<hr>
<h1 id="epoll与select、poll的对比"><a href="#epoll与select、poll的对比" class="headerlink" title="epoll与select、poll的对比"></a>epoll与select、poll的对比</h1><h2 id="1-用户态将文件描述符传入内核的方式"><a href="#1-用户态将文件描述符传入内核的方式" class="headerlink" title="1. 用户态将文件描述符传入内核的方式"></a>1. 用户态将文件描述符传入内核的方式</h2><ul>
<li>select：创建3个文件描述符集并拷贝到内核中，分别监听读、写、异常动作。这里受到单个进程可以打开的fd数量限制，默认是1024。</li>
<li>poll：将传入的struct pollfd结构体数组拷贝到内核中进行监听。</li>
<li>epoll：执行epoll_create会在内核的高速cache区中建立一颗红黑树以及就绪链表(该链表存储已经就绪的文件描述符)。接着用户执行的epoll_ctl函数添加文件描述符会在红黑树上增加相应的结点。</li>
</ul>
<h2 id="2-内核态检测文件描述符读写状态的方式"><a href="#2-内核态检测文件描述符读写状态的方式" class="headerlink" title="2. 内核态检测文件描述符读写状态的方式"></a>2. 内核态检测文件描述符读写状态的方式</h2><ul>
<li>select：采用轮询方式，遍历所有fd，最后返回一个描述符读写操作是否就绪的mask掩码，根据这个掩码给fd_set赋值。</li>
<li>poll：同样采用轮询方式，查询每个fd的状态，如果就绪则在等待队列中加入一项并继续遍历。</li>
<li>epoll：采用回调机制。在执行epoll_ctl的add操作时，不仅将文件描述符放到红黑树上，而且也注册了回调函数，内核在检测到某文件描述符可读&#x2F;可写时会调用回调函数，该回调函数将文件描述符放在就绪链表中。</li>
</ul>
<h2 id="3-找到就绪的文件描述符并传递给用户态的方式"><a href="#3-找到就绪的文件描述符并传递给用户态的方式" class="headerlink" title="3. 找到就绪的文件描述符并传递给用户态的方式"></a>3. 找到就绪的文件描述符并传递给用户态的方式</h2><ul>
<li>select：将之前传入的fd_set拷贝传出到用户态并返回就绪的文件描述符总数。用户态并不知道是哪些文件描述符处于就绪态，需要遍历来判断。</li>
<li>poll：将之前传入的fd数组拷贝传出用户态并返回就绪的文件描述符总数。用户态并不知道是哪些文件描述符处于就绪态，需要遍历来判断。</li>
<li>epoll：epoll_wait只用观察就绪链表中有无数据即可，最后将链表的数据返回给数组并返回就绪的数量。内核将就绪的文件描述符放在传入的数组中，所以只用遍历依次处理即可。这里返回的文件描述符是通过mmap让内核和用户空间共享同一块内存实现传递的，减少了不必要的拷贝。</li>
</ul>
<h2 id="4-重复监听的处理方式"><a href="#4-重复监听的处理方式" class="headerlink" title="4. 重复监听的处理方式"></a>4. 重复监听的处理方式</h2><ul>
<li>select：将新的监听文件描述符集合拷贝传入内核中，继续以上步骤。</li>
<li>poll：将新的struct pollfd结构体数组拷贝传入内核中，继续以上步骤。</li>
<li>epoll：无需重新构建红黑树，直接沿用已存在的即可。</li>
</ul>
<h2 id="epoll更高效的原因"><a href="#epoll更高效的原因" class="headerlink" title="epoll更高效的原因"></a>epoll更高效的原因</h2><ol>
<li>select和poll的动作基本一致，只是poll采用链表来进行文件描述符的存储，而select采用fd标注位来存放，所以select会受到最大连接数的限制，而poll不会。</li>
<li>select、poll、epoll虽然都会返回就绪的文件描述符数量。但是select和poll并不会明确指出是哪些文件描述符就绪，而epoll会。造成的区别就是，系统调用返回后，调用select和poll的程序需要遍历监听的整个文件描述符找到是谁处于就绪，而epoll则直接处理即可。</li>
<li>select、poll都需要将有关文件描述符的数据结构拷贝进内核，最后再拷贝出来。而epoll创建的有关文件描述符的数据结构本身就存于内核态中，系统调用返回时利用mmap()文件映射内存加速与内核空间的消息传递：即epoll使用mmap减少复制开销。</li>
<li>select、poll采用轮询的方式来检查文件描述符是否处于就绪态，而epoll采用回调机制。造成的结果就是，随着fd的增加，select和poll的效率会线性降低，而epoll不会受到太大影响，除非活跃的socket很多。</li>
<li>epoll的边缘触发模式效率高，系统不会充斥大量不关心的就绪文件描述符</li>
</ol>
<h4 id="epoll总结"><a href="#epoll总结" class="headerlink" title="epoll总结"></a>epoll总结</h4><p>在 select&#x2F;poll中，进程只有在调用一定的方法后，内核才对所有监视的文件描述符进行扫描，而<strong>epoll事先通过epoll_ctl()来注册一 个文件描述符，一旦基于某个文件描述符就绪时，内核会采用类似callback的回调机制，迅速激活这个文件描述符，当进程调用epoll_wait() 时便得到通知</strong>。(<code>此处去掉了遍历文件描述符，而是通过监听回调的的机制</code>。这正是epoll的魅力所在。</p>
</article><div
