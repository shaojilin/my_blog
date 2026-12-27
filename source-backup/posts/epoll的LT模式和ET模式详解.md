---
title: epoll的LT模式和ET模式详解
date: 2024-04-05T13:06:26.677Z
permalink: /2024/04/05/categories/epoll的LT模式和ET模式详解/
---

<!-- 正文由已发布页面 article-container 还原，原始 Markdown 若找回请替换 -->

<p>与 poll 的事件宏相比，epoll 新增了一个事件宏 EPOLLET，这就是所谓的边缘触发模式（Edge Trigger，ET），而默认的模式我们称为 水平触发模式（Level Trigger，LT）。这两种模式的区别在于：</p>
<p>对于水平触发模式，一个事件只要有，就会一直触发；<br>对于边缘触发模式，只有一个事件从无到有才会触发。<br>这两个词汇来自电学术语，你可以将 fd 上有数据认为是高电平，没有数据认为是低电平，将 fd 可写认为是高电平，fd 不可写认为是低电平。那么水平模式的触发条件是状态处于高电平，而边缘模式的触发条件是新来一次电信号将当前状态变为高电平，即：</p>
<p>水平模式的触发条件</p>
<figure class="highlight plaintext"><table><tr><td class="gutter"><pre><span class="line">1</span><br><span class="line">2</span><br></pre></td><td class="code"><pre><span class="line">1. 低电平 =&gt; 高电平</span><br><span class="line">2. 处于高电平状态</span><br></pre></td></tr></table></figure>


<p>边缘模式的触发条件</p>
<blockquote>
<p>低电平 &#x3D;&gt; 高电平</p>
</blockquote>
<blockquote>
<p>说的有点抽象，以 socket 的读事件为例，对于水平模式，只要 socket 上有未读完的数据，就会一直产生 EPOLLIN 事件；而对于边缘模式，socket 上每新来一次数据就会触发一次，如果上一次触发后，未将 socket 上的数据读完，也不会再触发，除非再新来一次数据。对于 socket 写事件，如果 socket 的 TCP 窗口一直不饱和，会一直触发 EPOLLOUT 事件；而对于边缘模式，只会触发一次，除非 TCP 窗口由不饱和变成饱和再一次变成不饱和，才会再次触发 EPOLLOUT 事件。</p>
</blockquote>
<p>socket 可读事件水平模式触发条件：</p>
<blockquote>
<p>socket上无数据 &#x3D;&gt; socket上有数据</p>
<p>socket处于有数据状态</p>
<p>socket 可读事件边缘模式触发条件：</p>
<p>socket上无数据 &#x3D;&gt; socket上有数据</p>
<p>socket又新来一次数据</p>
<p>socket 可写事件水平模式触发条件：</p>
<p>socket可写   &#x3D;&gt; socket可写</p>
<p>socket不可写 &#x3D;&gt; socket可写</p>
<p>socket 可写事件边缘模式触发条件</p>
<p>socket不可写 &#x3D;&gt; socket可写</p>
</blockquote>
<p>也就是说，如果对于一个非阻塞 socket，如果使用 epoll 边缘模式去检测数据是否可读，触发可读事件以后，一定要一次性把 socket 上的数据收取干净才行，也就是说一定要循环调用 recv 函数直到 recv 出错，错误码是EWOULDBLOCK（EAGAIN 一样）（此时表socket 上本次数据已经读完）；如果使用水平模式，则不用，你可以根据业务一次性收取固定的字节数，或者收完为止。边缘模式下收取数据的代码写法示例如下：</p>
<p>bool TcpSession::RecvEtMode()<br>{<br>   &#x2F;&#x2F;每次只收取256个字节<br>   char buff[256];<br>   while (true)<br>   {<br>       int nRecv &#x3D; ::recv(clientfd_, buff, 256, 0);<br>       if (nRecv &#x3D;&#x3D; -1)<br>       {<br>           if (errno &#x3D;&#x3D; EWOULDBLOCK)<br>               return true;<br>           else if (errno &#x3D;&#x3D; EINTR)<br>               continue;</p>
<pre><code>       return false;
   &#125;
   //对端关闭了socket
   else if (nRecv == 0)
       return false;

   inputBuffer_.add(buff, (size_t)nRecv);
</code></pre>
<p>   }</p>
<p>   return true;<br>}<br>复制<br>下面我们来看几个具体的例子来比较一下 LT 模式与 ET 模式的区别。</p>
<p>先来测试一下 LT 模式 与 ET 模式在处理读事件上的区别。</p>
<p>代码如下：</p>
<p>&#x2F;** </p>
<ul>
<li>验证epoll的LT与ET模式的区别, epoll_server.cpp</li>
<li>zhangyl 2019.04.01<br> *&#x2F;</li>
</ul>
<p>  #include&lt;sys&#x2F;types.h&gt;<br>  #include&lt;sys&#x2F;socket.h&gt;<br>  #include&lt;arpa&#x2F;inet.h&gt;<br>  #include&lt;unistd.h&gt;<br>  #include&lt;fcntl.h&gt;<br>  #include&lt;sys&#x2F;epoll.h&gt;<br>  #include&lt;poll.h&gt;<br>  #include<iostream><br>  #include&lt;string.h&gt;<br>  #include<vector><br>  #include&lt;errno.h&gt;<br>  #include<iostream></p>
<p>int main()<br>{<br>    &#x2F;&#x2F;创建一个监听socket<br>    int listenfd &#x3D; socket(AF_INET, SOCK_STREAM, 0);<br>    if (listenfd &#x3D;&#x3D; -1)<br>    {<br>        std::cout &lt;&lt; “create listen socket error” &lt;&lt; std::endl;<br>        return -1;<br>    }</p>
<pre><code>//设置重用ip地址和端口号
int on = 1;
setsockopt(listenfd, SOL_SOCKET, SO_REUSEADDR, (char*)&amp;on, sizeof(on));
setsockopt(listenfd, SOL_SOCKET, SO_REUSEPORT, (char*)&amp;on, sizeof(on));


//将监听socker设置为非阻塞的
int oldSocketFlag = fcntl(listenfd, F_GETFL, 0);
int newSocketFlag = oldSocketFlag | O_NONBLOCK;
if (fcntl(listenfd, F_SETFL, newSocketFlag) == -1)
&#123;
    close(listenfd);
    std::cout &lt;&lt; &quot;set listenfd to nonblock error&quot; &lt;&lt; std::endl;
    return -1;
&#125;

//初始化服务器地址
struct sockaddr_in bindaddr;
bindaddr.sin_family = AF_INET;
bindaddr.sin_addr.s_addr = htonl(INADDR_ANY);
bindaddr.sin_port = htons(3000);

if (bind(listenfd, (struct sockaddr*)&amp;bindaddr, sizeof(bindaddr)) == -1)
&#123;
    std::cout &lt;&lt; &quot;bind listen socker error.&quot; &lt;&lt; std::endl;
    close(listenfd);
    return -1;
&#125;

//启动监听
if (listen(listenfd, SOMAXCONN) == -1)
&#123;
    std::cout &lt;&lt; &quot;listen error.&quot; &lt;&lt; std::endl;
    close(listenfd);
    return -1;
&#125;


//创建epollfd
int epollfd = epoll_create(1);
if (epollfd == -1)
&#123;
    std::cout &lt;&lt; &quot;create epollfd error.&quot; &lt;&lt; std::endl;
    close(listenfd);
    return -1;
&#125;

epoll_event listen_fd_event;
listen_fd_event.data.fd = listenfd;
listen_fd_event.events = EPOLLIN;
//取消注释掉这一行，则使用ET模式
//listen_fd_event.events |= EPOLLET;

//将监听sokcet绑定到epollfd上去
if (epoll_ctl(epollfd, EPOLL_CTL_ADD, listenfd, &amp;listen_fd_event) == -1)
&#123;
    std::cout &lt;&lt; &quot;epoll_ctl error&quot; &lt;&lt; std::endl;
    close(listenfd);
    return -1;
&#125;

int n;
while (true)
&#123;
    epoll_event epoll_events[1024];
    n = epoll_wait(epollfd, epoll_events, 1024, 1000);
    if (n &lt; 0)
    &#123;
        //被信号中断
        if (errno == EINTR) 
            continue;

        //出错,退出
        break;
    &#125;
    else if (n == 0)
    &#123;
        //超时,继续
        continue;
    &#125;
    for (size_t i = 0; i &lt; n; ++i)
    &#123;
        //事件可读
        if (epoll_events[i].events &amp; EPOLLIN)
        &#123;
            if (epoll_events[i].data.fd == listenfd)
            &#123;
                //侦听socket,接受新连接
                struct sockaddr_in clientaddr;
                socklen_t clientaddrlen = sizeof(clientaddr);
                int clientfd = accept(listenfd, (struct sockaddr*)&amp;clientaddr, &amp;clientaddrlen);
                if (clientfd != -1)
                &#123;
                    int oldSocketFlag = fcntl(clientfd, F_GETFL, 0);
                    int newSocketFlag = oldSocketFlag | O_NONBLOCK;
                    if (fcntl(clientfd, F_SETFD, newSocketFlag) == -1)
                    &#123;
                        close(clientfd);
                        std::cout &lt;&lt; &quot;set clientfd to nonblocking error.&quot; &lt;&lt; std::endl;
                    &#125;
                    else
                    &#123;
                        epoll_event client_fd_event;
                        client_fd_event.data.fd = clientfd;
                        client_fd_event.events = EPOLLIN;
                        //取消注释这一行，则使用ET模式
                        //client_fd_event.events |= EPOLLET; 
                        if (epoll_ctl(epollfd, EPOLL_CTL_ADD, clientfd, &amp;client_fd_event) != -1)
                        &#123;
                            std::cout &lt;&lt; &quot;new client accepted,clientfd: &quot; &lt;&lt; clientfd &lt;&lt; std::endl;
                        &#125;
                        else
                        &#123;
                            std::cout &lt;&lt; &quot;add client fd to epollfd error&quot; &lt;&lt; std::endl;
                            close(clientfd);
                        &#125;
                    &#125;
                &#125;
            &#125;
            else
            &#123;
                std::cout &lt;&lt; &quot;client fd: &quot; &lt;&lt; epoll_events[i].data.fd &lt;&lt; &quot; recv data.&quot; &lt;&lt; std::endl;
                //普通clientfd
                char ch;
                //每次只收一个字节
                int m = recv(epoll_events[i].data.fd, &amp;ch, 1, 0);
                if (m == 0)
                &#123;
                    //对端关闭了连接，从epollfd上移除clientfd
                    if (epoll_ctl(epollfd, EPOLL_CTL_DEL, epoll_events[i].data.fd, NULL) != -1)
                    &#123;
                        std::cout &lt;&lt; &quot;client disconnected,clientfd:&quot; &lt;&lt; epoll_events[i].data.fd &lt;&lt; std::endl;
                    &#125;
                    close(epoll_events[i].data.fd);
                &#125;
                else if (m &lt; 0)
                &#123;
                    //出错
                    if (errno != EWOULDBLOCK &amp;&amp; errno != EINTR)
                    &#123;
                        if (epoll_ctl(epollfd, EPOLL_CTL_DEL, epoll_events[i].data.fd, NULL) != -1)
                        &#123;
                            std::cout &lt;&lt; &quot;client disconnected,clientfd:&quot; &lt;&lt; epoll_events[i].data.fd &lt;&lt; std::endl;
                        &#125;
                        close(epoll_events[i].data.fd);
                    &#125;
                &#125;
                else
                &#123;
                    //正常收到数据
                    std::cout &lt;&lt; &quot;recv from client:&quot; &lt;&lt; epoll_events[i].data.fd &lt;&lt; &quot;, &quot; &lt;&lt; ch &lt;&lt; std::endl;
                &#125;
            &#125;
        &#125;
        else if (epoll_events[i].events &amp; EPOLLERR)
        &#123;
            // TODO 暂不处理
        &#125;
    &#125;
&#125;

close(listenfd);
return 0;
</code></pre>
<p>}<br>复制<br>我们先来看水平模式的行为，将代码 79 行和 134 行注释掉则使用 LT 模式，我们编译下程序并运行：</p>
<p>[root@localhost testepoll]# g++ -g -o epoll_server epoll_server.cpp<br>[root@localhost testepoll]# .&#x2F;epoll_server<br>复制<br>然后再另外开启一个 shell 窗口，使用 nc 命令模拟一个客户端，连接服务器成功后，我们给服务器发送一个消息”abcef”：</p>
<p>[root@localhost ~]# nc -v 127.0.0.1 3000<br>Ncat: Version 7.50 ( <a target="_blank" rel="noopener" href="https://nmap.org/ncat">https://nmap.org/ncat</a> )<br>Ncat: Connected to 127.0.0.1:3000.<br>abcdef<br>复制<br>此时服务器端输出：</p>
<p>[root@localhost testepoll]# .&#x2F;epoll_server<br>new client accepted,clientfd: 5<br>client fd: 5 recv data.<br>recv from client:5, a<br>client fd: 5 recv data.<br>recv from client:5, b<br>client fd: 5 recv data.<br>recv from client:5, c<br>client fd: 5 recv data.<br>recv from client:5, d<br>client fd: 5 recv data.<br>recv from client:5, e<br>client fd: 5 recv data.<br>recv from client:5, f<br>client fd: 5 recv data.<br>recv from client:5,<br>复制<br>nc 命令实际发送了 a、b、c、d、e、f 和 \n 七个字符，由于服务器端使用的是 LT 模式，每次接收一个字符，只要 socket 接收缓冲区中仍有数据可读，POLLIN 事件就会一直触发，所以服务器一共有 7 次输出，直到 socket 接收缓冲区没有数据为止。</p>
<p>我们将代码 79 行和 134 行注释取消掉，使用 ET 模式再试一下，修改代码并重新编译，然后重新运行一下。再次使用 nc 命令模拟一个客户端连接后发送”abcef”，服务器只会有一次输出，效果如下：</p>
<p>由于使用了 ET 模式，只会触发一次 POLLIN 事件，如果此时没有新数据到来，就再也不会触发。所以，如果我们继续给服务器发送一条新数据，如 123，服务器将再次触发一次 POLLIN 事件，然后打印出字母 b，效果如下：</p>
<p>所以如果使用 ET 模式 处理读事件，切记要将该次 socket 上的数据收完。</p>
<p>再来测试一下 LT 模式 与 ET 模式在处理写事件上的区别。</p>
<p>修改上述代码如下：</p>
<p>&#x2F;**</p>
<ul>
<li>验证epoll的LT与ET模式的区别, epoll_server.cpp</li>
<li>zhangyl 2019.04.01<br> *&#x2F;</li>
</ul>
<p>  #include&lt;sys&#x2F;types.h&gt;<br>  #include&lt;sys&#x2F;socket.h&gt;<br>  #include&lt;arpa&#x2F;inet.h&gt;<br>  #include&lt;unistd.h&gt;<br>  #include&lt;fcntl.h&gt;<br>  #include&lt;sys&#x2F;epoll.h&gt;<br>  #include&lt;poll.h&gt;<br>  #include<iostream><br>  #include&lt;string.h&gt;<br>  #include<vector><br>  #include&lt;errno.h&gt;<br>  #include<iostream></p>
<p>int main()<br>{<br>    &#x2F;&#x2F;创建一个监听socket<br>    int listenfd &#x3D; socket(AF_INET, SOCK_STREAM, 0);<br>    if (listenfd &#x3D;&#x3D; -1)<br>    {<br>        std::cout &lt;&lt; “create listen socket error” &lt;&lt; std::endl;<br>        return -1;<br>    }</p>
<pre><code>//设置重用ip地址和端口号
int on = 1;
setsockopt(listenfd, SOL_SOCKET, SO_REUSEADDR, (char*)&amp; on, sizeof(on));
setsockopt(listenfd, SOL_SOCKET, SO_REUSEPORT, (char*)&amp; on, sizeof(on));


//将监听socker设置为非阻塞的
int oldSocketFlag = fcntl(listenfd, F_GETFL, 0);
int newSocketFlag = oldSocketFlag | O_NONBLOCK;
if (fcntl(listenfd, F_SETFL, newSocketFlag) == -1)
&#123;
    close(listenfd);
    std::cout &lt;&lt; &quot;set listenfd to nonblock error&quot; &lt;&lt; std::endl;
    return -1;
&#125;

//初始化服务器地址
struct sockaddr_in bindaddr;
bindaddr.sin_family = AF_INET;
bindaddr.sin_addr.s_addr = htonl(INADDR_ANY);
bindaddr.sin_port = htons(3000);

if (bind(listenfd, (struct sockaddr*) &amp; bindaddr, sizeof(bindaddr)) == -1)
&#123;
    std::cout &lt;&lt; &quot;bind listen socker error.&quot; &lt;&lt; std::endl;
    close(listenfd);
    return -1;
&#125;

//启动监听
if (listen(listenfd, SOMAXCONN) == -1)
&#123;
    std::cout &lt;&lt; &quot;listen error.&quot; &lt;&lt; std::endl;
    close(listenfd);
    return -1;
&#125;


//创建epollfd
int epollfd = epoll_create(1);
if (epollfd == -1)
&#123;
    std::cout &lt;&lt; &quot;create epollfd error.&quot; &lt;&lt; std::endl;
    close(listenfd);
    return -1;
&#125;

epoll_event listen_fd_event;
listen_fd_event.data.fd = listenfd;
listen_fd_event.events = EPOLLIN;
//取消注释掉这一行，则使用ET模式
//listen_fd_event.events |= EPOLLET;

//将监听sokcet绑定到epollfd上去
if (epoll_ctl(epollfd, EPOLL_CTL_ADD, listenfd, &amp;listen_fd_event) == -1)
&#123;
    std::cout &lt;&lt; &quot;epoll_ctl error&quot; &lt;&lt; std::endl;
    close(listenfd);
    return -1;
&#125;

int n;
while (true)
&#123;
    epoll_event epoll_events[1024];
    n = epoll_wait(epollfd, epoll_events, 1024, 1000);
    if (n &lt; 0)
    &#123;
        //被信号中断
        if (errno == EINTR)
            continue;

        //出错,退出
        break;
    &#125;
    else if (n == 0)
    &#123;
        //超时,继续
        continue;
    &#125;
    for (size_t i = 0; i &lt; n; ++i)
    &#123;
        //事件可读
        if (epoll_events[i].events &amp; EPOLLIN)
        &#123;
            if (epoll_events[i].data.fd == listenfd)
            &#123;
                //侦听socket,接受新连接
                struct sockaddr_in clientaddr;
                socklen_t clientaddrlen = sizeof(clientaddr);
                int clientfd = accept(listenfd, (struct sockaddr*) &amp; clientaddr, &amp;clientaddrlen);
                if (clientfd != -1)
                &#123;
                    int oldSocketFlag = fcntl(clientfd, F_GETFL, 0);
                    int newSocketFlag = oldSocketFlag | O_NONBLOCK;
                    if (fcntl(clientfd, F_SETFD, newSocketFlag) == -1)
                    &#123;
                        close(clientfd);
                        std::cout &lt;&lt; &quot;set clientfd to nonblocking error.&quot; &lt;&lt; std::endl;
                    &#125;
                    else
                    &#123;
                        epoll_event client_fd_event;
                        client_fd_event.data.fd = clientfd;
                        //同时侦听新来连接socket的读和写时间
                        client_fd_event.events = EPOLLIN | EPOLLOUT;
                        //取消注释这一行，则使用ET模式
                        //client_fd_event.events |= EPOLLET; 
                        if (epoll_ctl(epollfd, EPOLL_CTL_ADD, clientfd, &amp;client_fd_event) != -1)
                        &#123;
                            std::cout &lt;&lt; &quot;new client accepted,clientfd: &quot; &lt;&lt; clientfd &lt;&lt; std::endl;
                        &#125;
                        else
                        &#123;
                            std::cout &lt;&lt; &quot;add client fd to epollfd error&quot; &lt;&lt; std::endl;
                            close(clientfd);
                        &#125;
                    &#125;
                &#125;
            &#125;
            else
            &#123;
                std::cout &lt;&lt; &quot;client fd: &quot; &lt;&lt; epoll_events[i].data.fd &lt;&lt; &quot; recv data.&quot; &lt;&lt; std::endl;
                //普通clientfd
                char recvbuf[1024] = &#123; 0 &#125;;
                //每次只收一个字节
                int m = recv(epoll_events[i].data.fd, recvbuf, 1024, 0);
                if (m == 0)
                &#123;
                    //对端关闭了连接，从epollfd上移除clientfd
                    if (epoll_ctl(epollfd, EPOLL_CTL_DEL, epoll_events[i].data.fd, NULL) != -1)
                    &#123;
                        std::cout &lt;&lt; &quot;client disconnected,clientfd:&quot; &lt;&lt; epoll_events[i].data.fd &lt;&lt; std::endl;
                    &#125;
                    close(epoll_events[i].data.fd);
                &#125;
                else if (m &lt; 0)
                &#123;
                    //出错
                    if (errno != EWOULDBLOCK &amp;&amp; errno != EINTR)
                    &#123;
                        if (epoll_ctl(epollfd, EPOLL_CTL_DEL, epoll_events[i].data.fd, NULL) != -1)
                        &#123;
                            std::cout &lt;&lt; &quot;client disconnected,clientfd:&quot; &lt;&lt; epoll_events[i].data.fd &lt;&lt; std::endl;
                        &#125;
                        close(epoll_events[i].data.fd);
                    &#125;
                &#125;
                else
                &#123;
                    //正常收到数据
                    std::cout &lt;&lt; &quot;recv from client:&quot; &lt;&lt; epoll_events[i].data.fd &lt;&lt; &quot;, &quot; &lt;&lt; recvbuf &lt;&lt; std::endl;
                &#125;
            &#125;
        &#125;
        else if (epoll_events[i].events &amp; EPOLLOUT)
        &#123;
            //只处理客户端fd的可写事件
            if (epoll_events[i].data.fd != listenfd)
            &#123;
                //打印结果
                std::cout &lt;&lt; &quot;EPOLLOUT triggered,clientfd:&quot; &lt;&lt; epoll_events[i].data.fd &lt;&lt; std::endl;
            &#125;
        &#125;
        else if (epoll_events[i].events &amp; EPOLLERR)
        &#123;
            // TODO 暂不处理
        &#125;
    &#125;
&#125;

close(listenfd);
return 0;
</code></pre>
<p>}</p>
<p>上述代码中，我们对新来的连接 fd 同时注册读和写事件（代码 133 行），再次编译程序执行：</p>
<p>[root@iZ238vnojlyZ testepollet]# vi epoll.cpp<br>[root@iZ238vnojlyZ testepollet]# g++ -g -o epoll epoll_server.cpp<br>[root@iZ238vnojlyZ testepollet]# .&#x2F;epoll_server</p>
<p>然后使用 nc 命令模拟一个客户端去连接 epoll_server：</p>
<p>[root@iZ238vnojlyZ ~]# nc -v 127.0.0.1 3000<br>Ncat: Version 6.40 ( <a target="_blank" rel="noopener" href="http://nmap.org/ncat">http://nmap.org/ncat</a> )<br>Ncat: Connected to 127.0.0.1:3000.</p>
<p>此时服务器端（epoll_server）会疯狂的输出可写事件触发消息：</p>
<p>之所以是这样，是因为我们注册了可写事件且使用的是 LT 模式，LT 模式下，由于这里的服务器端对应的客户端 fd 一直是可写的，有写事件一直触发，所以看到屏幕不断输出。</p>
<p>我们再将服务器端与客户端建立连接时新建的 fd 设置为 ET 模式再实验一下：</p>
<p>&#x2F;**</p>
<ul>
<li>验证epoll的LT与ET模式的区别, epoll_server.cpp</li>
<li>zhangyl 2019.04.01<br> *&#x2F;</li>
</ul>
<p>  #include&lt;sys&#x2F;types.h&gt;<br>  #include&lt;sys&#x2F;socket.h&gt;<br>  #include&lt;arpa&#x2F;inet.h&gt;<br>  #include&lt;unistd.h&gt;<br>  #include&lt;fcntl.h&gt;<br>  #include&lt;sys&#x2F;epoll.h&gt;<br>  #include&lt;poll.h&gt;<br>  #include<iostream><br>  #include&lt;string.h&gt;<br>  #include<vector><br>  #include&lt;errno.h&gt;<br>  #include<iostream></p>
<p>int main()<br>{<br>    &#x2F;&#x2F;创建一个监听socket<br>    int listenfd &#x3D; socket(AF_INET, SOCK_STREAM, 0);<br>    if (listenfd &#x3D;&#x3D; -1)<br>    {<br>        std::cout &lt;&lt; “create listen socket error” &lt;&lt; std::endl;<br>        return -1;<br>    }</p>
<figure class="highlight c"><table><tr><td class="gutter"><pre><span class="line">1</span><br><span class="line">2</span><br><span class="line">3</span><br><span class="line">4</span><br></pre></td><td class="code"><pre><span class="line"><span class="comment">//设置重用ip地址和端口号</span></span><br><span class="line"><span class="type">int</span> on = <span class="number">1</span>;</span><br><span class="line">setsockopt(listenfd, SOL_SOCKET, SO_REUSEADDR, (<span class="type">char</span>*)&amp; on, <span class="keyword">sizeof</span>(on));</span><br><span class="line">setsockopt(listenfd, SOL_SOCKET, SO_REUSEPORT, (<span class="type">char</span>*)&amp; on, <span class="keyword">sizeof</span>(on));</span><br></pre></td></tr></table></figure>


<pre><code>//将监听socker设置为非阻塞的
int oldSocketFlag = fcntl(listenfd, F_GETFL, 0);
int newSocketFlag = oldSocketFlag | O_NONBLOCK;
if (fcntl(listenfd, F_SETFL, newSocketFlag) == -1)
&#123;
    close(listenfd);
    std::cout &lt;&lt; &quot;set listenfd to nonblock error&quot; &lt;&lt; std::endl;
    return -1;
&#125;

//初始化服务器地址
struct sockaddr_in bindaddr;
bindaddr.sin_family = AF_INET;
bindaddr.sin_addr.s_addr = htonl(INADDR_ANY);
bindaddr.sin_port = htons(3000);

if (bind(listenfd, (struct sockaddr*) &amp; bindaddr, sizeof(bindaddr)) == -1)
&#123;
    std::cout &lt;&lt; &quot;bind listen socker error.&quot; &lt;&lt; std::endl;
    close(listenfd);
    return -1;
&#125;

//启动监听
if (listen(listenfd, SOMAXCONN) == -1)
&#123;
    std::cout &lt;&lt; &quot;listen error.&quot; &lt;&lt; std::endl;
    close(listenfd);
    return -1;
&#125;
</code></pre>
<figure class="highlight c++"><table><tr><td class="gutter"><pre><span class="line">1</span><br><span class="line">2</span><br><span class="line">3</span><br><span class="line">4</span><br><span class="line">5</span><br><span class="line">6</span><br><span class="line">7</span><br><span class="line">8</span><br><span class="line">9</span><br><span class="line">10</span><br><span class="line">11</span><br><span class="line">12</span><br><span class="line">13</span><br><span class="line">14</span><br><span class="line">15</span><br><span class="line">16</span><br><span class="line">17</span><br><span class="line">18</span><br><span class="line">19</span><br><span class="line">20</span><br><span class="line">21</span><br><span class="line">22</span><br><span class="line">23</span><br><span class="line">24</span><br><span class="line">25</span><br><span class="line">26</span><br><span class="line">27</span><br><span class="line">28</span><br><span class="line">29</span><br><span class="line">30</span><br><span class="line">31</span><br><span class="line">32</span><br><span class="line">33</span><br><span class="line">34</span><br><span class="line">35</span><br><span class="line">36</span><br><span class="line">37</span><br><span class="line">38</span><br><span class="line">39</span><br><span class="line">40</span><br><span class="line">41</span><br><span class="line">42</span><br><span class="line">43</span><br><span class="line">44</span><br><span class="line">45</span><br><span class="line">46</span><br><span class="line">47</span><br><span class="line">48</span><br><span class="line">49</span><br><span class="line">50</span><br><span class="line">51</span><br><span class="line">52</span><br><span class="line">53</span><br><span class="line">54</span><br><span class="line">55</span><br><span class="line">56</span><br><span class="line">57</span><br><span class="line">58</span><br><span class="line">59</span><br><span class="line">60</span><br><span class="line">61</span><br><span class="line">62</span><br><span class="line">63</span><br><span class="line">64</span><br><span class="line">65</span><br><span class="line">66</span><br><span class="line">67</span><br><span class="line">68</span><br><span class="line">69</span><br><span class="line">70</span><br><span class="line">71</span><br><span class="line">72</span><br><span class="line">73</span><br><span class="line">74</span><br><span class="line">75</span><br><span class="line">76</span><br><span class="line">77</span><br><span class="line">78</span><br><span class="line">79</span><br><span class="line">80</span><br><span class="line">81</span><br><span class="line">82</span><br><span class="line">83</span><br><span class="line">84</span><br><span class="line">85</span><br><span class="line">86</span><br><span class="line">87</span><br><span class="line">88</span><br><span class="line">89</span><br><span class="line">90</span><br><span class="line">91</span><br><span class="line">92</span><br><span class="line">93</span><br><span class="line">94</span><br><span class="line">95</span><br><span class="line">96</span><br><span class="line">97</span><br><span class="line">98</span><br><span class="line">99</span><br><span class="line">100</span><br><span class="line">101</span><br><span class="line">102</span><br><span class="line">103</span><br><span class="line">104</span><br><span class="line">105</span><br><span class="line">106</span><br><span class="line">107</span><br><span class="line">108</span><br><span class="line">109</span><br><span class="line">110</span><br><span class="line">111</span><br><span class="line">112</span><br><span class="line">113</span><br><span class="line">114</span><br><span class="line">115</span><br><span class="line">116</span><br><span class="line">117</span><br><span class="line">118</span><br><span class="line">119</span><br><span class="line">120</span><br><span class="line">121</span><br><span class="line">122</span><br><span class="line">123</span><br><span class="line">124</span><br><span class="line">125</span><br><span class="line">126</span><br><span class="line">127</span><br><span class="line">128</span><br><span class="line">129</span><br><span class="line">130</span><br><span class="line">131</span><br><span class="line">132</span><br><span class="line">133</span><br><span class="line">134</span><br><span class="line">135</span><br><span class="line">136</span><br><span class="line">137</span><br><span class="line">138</span><br><span class="line">139</span><br><span class="line">140</span><br><span class="line">141</span><br><span class="line">142</span><br><span class="line">143</span><br><span class="line">144</span><br><span class="line">145</span><br></pre></td><td class="code"><pre><span class="line"><span class="comment">//创建epollfd</span></span><br><span class="line"><span class="type">int</span> epollfd = <span class="built_in">epoll_create</span>(<span class="number">1</span>);</span><br><span class="line"><span class="keyword">if</span> (epollfd == <span class="number">-1</span>)</span><br><span class="line">&#123;</span><br><span class="line">    std::cout &lt;&lt; <span class="string">&quot;create epollfd error.&quot;</span> &lt;&lt; std::endl;</span><br><span class="line">    <span class="built_in">close</span>(listenfd);</span><br><span class="line">    <span class="keyword">return</span> <span class="number">-1</span>;</span><br><span class="line">&#125;</span><br><span class="line"></span><br><span class="line">epoll_event listen_fd_event;</span><br><span class="line">listen_fd_event.data.fd = listenfd;</span><br><span class="line">listen_fd_event.events = EPOLLIN;</span><br><span class="line"><span class="comment">//取消注释掉这一行，则使用ET模式</span></span><br><span class="line"><span class="comment">//listen_fd_event.events |= EPOLLET;</span></span><br><span class="line"></span><br><span class="line"><span class="comment">//将监听sokcet绑定到epollfd上去</span></span><br><span class="line"><span class="keyword">if</span> (<span class="built_in">epoll_ctl</span>(epollfd, EPOLL_CTL_ADD, listenfd, &amp;listen_fd_event) == <span class="number">-1</span>)</span><br><span class="line">&#123;</span><br><span class="line">    std::cout &lt;&lt; <span class="string">&quot;epoll_ctl error&quot;</span> &lt;&lt; std::endl;</span><br><span class="line">    <span class="built_in">close</span>(listenfd);</span><br><span class="line">    <span class="keyword">return</span> <span class="number">-1</span>;</span><br><span class="line">&#125;</span><br><span class="line"></span><br><span class="line"><span class="type">int</span> n;</span><br><span class="line"><span class="keyword">while</span> (<span class="literal">true</span>)</span><br><span class="line">&#123;</span><br><span class="line">    epoll_event epoll_events[<span class="number">1024</span>];</span><br><span class="line">    n = <span class="built_in">epoll_wait</span>(epollfd, epoll_events, <span class="number">1024</span>, <span class="number">1000</span>);</span><br><span class="line">    <span class="keyword">if</span> (n &lt; <span class="number">0</span>)</span><br><span class="line">    &#123;</span><br><span class="line">        <span class="comment">//被信号中断</span></span><br><span class="line">        <span class="keyword">if</span> (errno == EINTR)</span><br><span class="line">            <span class="keyword">continue</span>;</span><br><span class="line"></span><br><span class="line">        <span class="comment">//出错,退出</span></span><br><span class="line">        <span class="keyword">break</span>;</span><br><span class="line">    &#125;</span><br><span class="line">    <span class="keyword">else</span> <span class="keyword">if</span> (n == <span class="number">0</span>)</span><br><span class="line">    &#123;</span><br><span class="line">        <span class="comment">//超时,继续</span></span><br><span class="line">        <span class="keyword">continue</span>;</span><br><span class="line">    &#125;</span><br><span class="line">    <span class="keyword">for</span> (<span class="type">size_t</span> i = <span class="number">0</span>; i &lt; n; ++i)</span><br><span class="line">    &#123;</span><br><span class="line">        <span class="comment">//事件可读</span></span><br><span class="line">        <span class="keyword">if</span> (epoll_events[i].events &amp; EPOLLIN)</span><br><span class="line">        &#123;</span><br><span class="line">            <span class="keyword">if</span> (epoll_events[i].data.fd == listenfd)</span><br><span class="line">            &#123;</span><br><span class="line">                <span class="comment">//侦听socket,接受新连接</span></span><br><span class="line">                <span class="keyword">struct</span> <span class="title class_">sockaddr_in</span> clientaddr;</span><br><span class="line">                <span class="type">socklen_t</span> clientaddrlen = <span class="built_in">sizeof</span>(clientaddr);</span><br><span class="line">                <span class="type">int</span> clientfd = <span class="built_in">accept</span>(listenfd, (<span class="keyword">struct</span> sockaddr*) &amp; clientaddr, &amp;clientaddrlen);</span><br><span class="line">                <span class="keyword">if</span> (clientfd != <span class="number">-1</span>)</span><br><span class="line">                &#123;</span><br><span class="line">                    <span class="type">int</span> oldSocketFlag = <span class="built_in">fcntl</span>(clientfd, F_GETFL, <span class="number">0</span>);</span><br><span class="line">                    <span class="type">int</span> newSocketFlag = oldSocketFlag | O_NONBLOCK;</span><br><span class="line">                    <span class="keyword">if</span> (<span class="built_in">fcntl</span>(clientfd, F_SETFD, newSocketFlag) == <span class="number">-1</span>)</span><br><span class="line">                    &#123;</span><br><span class="line">                        <span class="built_in">close</span>(clientfd);</span><br><span class="line">                        std::cout &lt;&lt; <span class="string">&quot;set clientfd to nonblocking error.&quot;</span> &lt;&lt; std::endl;</span><br><span class="line">                    &#125;</span><br><span class="line">                    <span class="keyword">else</span></span><br><span class="line">                    &#123;</span><br><span class="line">                        epoll_event client_fd_event;</span><br><span class="line">                        client_fd_event.data.fd = clientfd;</span><br><span class="line">                        <span class="comment">//同时侦听新来连接socket的读和写时间</span></span><br><span class="line">                        client_fd_event.events = EPOLLIN | EPOLLOUT;</span><br><span class="line">                        <span class="comment">//取消注释这一行，则使用ET模式</span></span><br><span class="line">                        client_fd_event.events |= EPOLLET; </span><br><span class="line">                        <span class="keyword">if</span> (<span class="built_in">epoll_ctl</span>(epollfd, EPOLL_CTL_ADD, clientfd, &amp;client_fd_event) != <span class="number">-1</span>)</span><br><span class="line">                        &#123;</span><br><span class="line">                            std::cout &lt;&lt; <span class="string">&quot;new client accepted,clientfd: &quot;</span> &lt;&lt; clientfd &lt;&lt; std::endl;</span><br><span class="line">                        &#125;</span><br><span class="line">                        <span class="keyword">else</span></span><br><span class="line">                        &#123;</span><br><span class="line">                            std::cout &lt;&lt; <span class="string">&quot;add client fd to epollfd error&quot;</span> &lt;&lt; std::endl;</span><br><span class="line">                            <span class="built_in">close</span>(clientfd);</span><br><span class="line">                        &#125;</span><br><span class="line">                    &#125;</span><br><span class="line">                &#125;</span><br><span class="line">            &#125;</span><br><span class="line">            <span class="keyword">else</span></span><br><span class="line">            &#123;</span><br><span class="line">                std::cout &lt;&lt; <span class="string">&quot;client fd: &quot;</span> &lt;&lt; epoll_events[i].data.fd &lt;&lt; <span class="string">&quot; recv data.&quot;</span> &lt;&lt; std::endl;</span><br><span class="line">                <span class="comment">//普通clientfd</span></span><br><span class="line">                <span class="type">char</span> recvbuf[<span class="number">1024</span>] = &#123; <span class="number">0</span> &#125;;</span><br><span class="line">                <span class="comment">//每次只收一个字节</span></span><br><span class="line">                <span class="type">int</span> m = <span class="built_in">recv</span>(epoll_events[i].data.fd, recvbuf, <span class="number">1024</span>, <span class="number">0</span>);</span><br><span class="line">                <span class="keyword">if</span> (m == <span class="number">0</span>)</span><br><span class="line">                &#123;</span><br><span class="line">                    <span class="comment">//对端关闭了连接，从epollfd上移除clientfd</span></span><br><span class="line">                    <span class="keyword">if</span> (<span class="built_in">epoll_ctl</span>(epollfd, EPOLL_CTL_DEL, epoll_events[i].data.fd, <span class="literal">NULL</span>) != <span class="number">-1</span>)</span><br><span class="line">                    &#123;</span><br><span class="line">                        std::cout &lt;&lt; <span class="string">&quot;client disconnected,clientfd:&quot;</span> &lt;&lt; epoll_events[i].data.fd &lt;&lt; std::endl;</span><br><span class="line">                    &#125;</span><br><span class="line">                    <span class="built_in">close</span>(epoll_events[i].data.fd);</span><br><span class="line">                &#125;</span><br><span class="line">                <span class="keyword">else</span> <span class="keyword">if</span> (m &lt; <span class="number">0</span>)</span><br><span class="line">                &#123;</span><br><span class="line">                    <span class="comment">//出错</span></span><br><span class="line">                    <span class="keyword">if</span> (errno != EWOULDBLOCK &amp;&amp; errno != EINTR)</span><br><span class="line">                    &#123;</span><br><span class="line">                        <span class="keyword">if</span> (<span class="built_in">epoll_ctl</span>(epollfd, EPOLL_CTL_DEL, epoll_events[i].data.fd, <span class="literal">NULL</span>) != <span class="number">-1</span>)</span><br><span class="line">                        &#123;</span><br><span class="line">                            std::cout &lt;&lt; <span class="string">&quot;client disconnected,clientfd:&quot;</span> &lt;&lt; epoll_events[i].data.fd &lt;&lt; std::endl;</span><br><span class="line">                        &#125;</span><br><span class="line">                        <span class="built_in">close</span>(epoll_events[i].data.fd);</span><br><span class="line">                    &#125;</span><br><span class="line">                &#125;</span><br><span class="line">                <span class="keyword">else</span></span><br><span class="line">                &#123;</span><br><span class="line">                    <span class="comment">//正常收到数据</span></span><br><span class="line">                    std::cout &lt;&lt; <span class="string">&quot;recv from client:&quot;</span> &lt;&lt; epoll_events[i].data.fd &lt;&lt; <span class="string">&quot;, &quot;</span> &lt;&lt; recvbuf &lt;&lt; std::endl;</span><br><span class="line">                   </span><br><span class="line">                    epoll_event client_fd_event;</span><br><span class="line">                    client_fd_event.data.fd = epoll_events[i].data.fd;</span><br><span class="line">                    <span class="comment">//再次给clientfd注册检测可写事件</span></span><br><span class="line">                    client_fd_event.events = EPOLLIN | EPOLLOUT | EPOLLET;</span><br><span class="line">                    <span class="keyword">if</span> (<span class="built_in">epoll_ctl</span>(epollfd, EPOLL_CTL_MOD, epoll_events[i].data.fd, &amp;client_fd_event) != <span class="number">-1</span>)</span><br><span class="line">                    &#123;</span><br><span class="line">                        std::cout &lt;&lt; <span class="string">&quot;epoll_ctl successfully, mode: EPOLL_CTL_MOD, clientfd:&quot;</span> &lt;&lt; epoll_events[i].data.fd &lt;&lt; std::endl;</span><br><span class="line">                    &#125;</span><br><span class="line"></span><br><span class="line">                &#125;</span><br><span class="line">            &#125;</span><br><span class="line">        &#125;</span><br><span class="line">        <span class="keyword">else</span> <span class="keyword">if</span> (epoll_events[i].events &amp; EPOLLOUT)</span><br><span class="line">        &#123;</span><br><span class="line">            <span class="comment">//只处理客户端fd的可写事件</span></span><br><span class="line">            <span class="keyword">if</span> (epoll_events[i].data.fd != listenfd)</span><br><span class="line">            &#123;</span><br><span class="line">                <span class="comment">//打印结果</span></span><br><span class="line">                std::cout &lt;&lt; <span class="string">&quot;EPOLLOUT triggered,clientfd:&quot;</span> &lt;&lt; epoll_events[i].data.fd &lt;&lt; std::endl;</span><br><span class="line">            &#125;</span><br><span class="line">        &#125;</span><br><span class="line">        <span class="keyword">else</span> <span class="keyword">if</span> (epoll_events[i].events &amp; EPOLLERR)</span><br><span class="line">        &#123;</span><br><span class="line">            <span class="comment">// TODO 暂不处理</span></span><br><span class="line">        &#125;</span><br><span class="line">    &#125;</span><br><span class="line">&#125;</span><br><span class="line"></span><br><span class="line"><span class="built_in">close</span>(listenfd);</span><br><span class="line"><span class="keyword">return</span> <span class="number">0</span>;</span><br></pre></td></tr></table></figure>
<p>}<br>复制<br>上述逻辑中，服务器端在每次收到客户端消息时会重新给客户端 fd 注册检测可写事件（EPOLLOUT），重新编译代码，启动 epoll_server，再次使用 nc 命令模拟客户端给 epoll_server 发送几条消息，结果如下：</p>
<p>通过上述输出，我们可以发现，epoll_server 使用 ET 模式下即使给客户端 fd 注册了检测可写事件不会一直触发，只会触发一次，触发完后只有再次注册检测可写事件才会继续触发，这里是靠客户端来新消息驱动再次注册检测可写事件。也就是说，如果我们使用 ET 模式去处理可写事件时不必像 LT 模式那样为了避免不必要的可写触发在触发后需要立即移除检测可写事件。</p>
<p>这就意味着，使用 LT 模式，如果你的实现依赖于可写事件触发去发送数据，那么你一定要在数据发送完之后移除检测可写事件，避免没有数据发送时无意义的触发；使用 ET 模式时，如果你的实现也依赖于可写事件触发去发送数据，可写事件触发后，你调用 send 函数（Linux 平台也可以使用 write）去发送数据，如果数据本次不能全部发送完（对于非阻塞的 socket，此时 send 函数返回 -1，错误码为 EAGAIN 或 EWOULDBLOCK），你一定要继续注册检测可写事件，否则你剩余的数据就再也没有机会发送了，因为 ET 模式的可写事件再也不会触发。</p>
<p>最后容我再啰嗦几句，总结起来：</p>
<p>LT 模式下，读事件触发后，可以按需收取想要的字节数，不用把本次接收到的数据收取干净（即不用循环到 recv 或者 read 函数返回 -1，错误码为 EWOULDBLOCK 或 EAGAIN）；ET 模式下，读事件必须把数据收取干净，因为你不一定有下一次机会再收取数据了，即使有机会，也可能存在上次没读完的数据没有及时处理，造成客户端响应延迟。<br>LT 模式下，不需要写事件一定要及时移除，避免不必要的触发，浪费 CPU 资源；ET 模式下，写事件触发后，如果还需要下一次的写事件触发来驱动任务（例如发上次剩余的数据），你需要继续注册一次检测可写事件。<br>LT 模式和 ET 模式各有优缺点，无所谓孰优孰劣。使用 LT 模式，我们可以自由决定每次收取多少字节（对于普通 socket）或何时接收连接（对于侦听 socket），但是可能会导致多次触发；使用 ET 模式，我们必须每次都要将数据收完（对于普通 socket）或必须理解调用 accept 接收连接（对于侦听socket），其优点是触发次数少。</p>
<p>文章分享自微信公众号：</p>
<p>高性能服务器开发<br>复制公众号名称<br>本文参与 腾讯云自媒体分享计划 ，欢迎热爱写作的你一起参与！</p>
<p>作者：张小方<br>原始发表时间：2020-05-28<br>如有侵权，请联系 <a href="mailto:&#99;&#x6c;&#111;&#x75;&#x64;&#x63;&#111;&#x6d;&#x6d;&#117;&#x6e;&#105;&#116;&#x79;&#x40;&#x74;&#x65;&#x6e;&#99;&#101;&#110;&#116;&#46;&#99;&#111;&#109;">&#99;&#x6c;&#111;&#x75;&#x64;&#x63;&#111;&#x6d;&#x6d;&#117;&#x6e;&#105;&#116;&#x79;&#x40;&#x74;&#x65;&#x6e;&#99;&#101;&#110;&#116;&#46;&#99;&#111;&#109;</a> 删除。</p>
</article><div
