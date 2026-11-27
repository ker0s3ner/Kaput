#include <algorithm>
#include <chrono>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <set>
#include <sstream>
#include <string>
#include <thread>
#include <vector>
#ifdef _WIN32
#include <winsock2.h>
#include <ws2tcpip.h>
#pragma comment(lib, "Ws2_32.lib")
#else
#include <sys/types.h>
#include <sys/socket.h>
#include <netdb.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/select.h>
#endif
static std::filesystem::path config(){
#ifdef _WIN32
 const char* appdata=std::getenv("APPDATA");if(appdata)return std::filesystem::path(appdata)/"Kaput"/"settings.conf";
#endif
 const char* h=std::getenv("HOME");
#ifdef _WIN32
 if(!h)h=std::getenv("USERPROFILE");
#endif
 return std::filesystem::path(h?h:".")/".config"/"kaput"/"settings.conf";}
static std::string default_target(){std::ifstream f(config());std::string line;while(std::getline(f,line))if(line.rfind("default_target=",0)==0)return line.substr(15);return "";}
static std::string ask(const std::string&p){std::cout<<p;std::string s;std::getline(std::cin,s);return s;}
static bool first_run(){auto p=config();if(std::filesystem::exists(p))return true;std::cout<<"\n  KAPUT  /  FIRST RUN\n  ─────────────────────────────────────────\n  Authorized security research toolkit\n  Configure a default target (optional).\n\n";auto target=ask("  Default target [blank to skip]: ");std::error_code ec;std::filesystem::create_directories(p.parent_path(),ec);std::ofstream f(p);if(!f)return false;f<<"setup_complete=true\n";if(!target.empty())f<<"default_target="<<target<<"\n";std::cout<<"  Setup saved: "<<p<<"\n";return true;}
static std::vector<int> ports(const std::string&s){std::set<int> out;std::stringstream ss(s);std::string part;while(std::getline(ss,part,',')){auto dash=part.find('-');try{if(dash==std::string::npos){int n=std::stoi(part);if(n<1||n>65535)throw 1;out.insert(n);}else{int a=std::stoi(part.substr(0,dash)),b=std::stoi(part.substr(dash+1));if(a<1||b<a||b>65535||b-a>4096)throw 1;for(int n=a;n<=b;n++)out.insert(n);}}catch(...){throw std::runtime_error("Invalid ports (use 1..65535; range capped at 4096)");}}if(out.empty())throw std::runtime_error("Enter at least one port");return {out.begin(),out.end()};}
static void resolve(const std::string&host){addrinfo hints{};hints.ai_family=AF_UNSPEC;hints.ai_socktype=SOCK_STREAM;addrinfo*res=nullptr;int rc=getaddrinfo(host.c_str(),nullptr,&hints,&res);if(rc){std::cout<<"  Lookup failed.\n";return;}std::set<std::string> ips;char buf[NI_MAXHOST];for(auto*p=res;p;p=p->ai_next)if(!getnameinfo(p->ai_addr,(socklen_t)p->ai_addrlen,buf,sizeof(buf),nullptr,0,NI_NUMERICHOST))ips.insert(buf);freeaddrinfo(res);for(auto&i:ips)std::cout<<"  "<<i<<"\n";if(ips.empty())std::cout<<"  No addresses returned.\n";}
static bool tcp(const std::string&host,int port){addrinfo hints{};hints.ai_family=AF_UNSPEC;hints.ai_socktype=SOCK_STREAM;addrinfo*res=nullptr;auto ps=std::to_string(port);if(getaddrinfo(host.c_str(),ps.c_str(),&hints,&res))return false;bool open=false;for(auto*p=res;p&&!open;p=p->ai_next){
#ifdef _WIN32
 SOCKET s=socket(p->ai_family,p->ai_socktype,p->ai_protocol);if(s==INVALID_SOCKET)continue;u_long mode=1;ioctlsocket(s,FIONBIO,&mode);int r=connect(s,p->ai_addr,(int)p->ai_addrlen);if(r==SOCKET_ERROR){fd_set w;FD_ZERO(&w);FD_SET(s,&w);timeval tv{0,350000};if(select(0,nullptr,&w,nullptr,&tv)>0){int e=0;int len=sizeof(e);getsockopt(s,SOL_SOCKET,SO_ERROR,(char*)&e,&len);open=e==0;}}closesocket(s);
#else
 int s=socket(p->ai_family,p->ai_socktype,p->ai_protocol);if(s<0)continue;fcntl(s,F_SETFL,O_NONBLOCK);int r=connect(s,p->ai_addr,p->ai_addrlen);if(r<0){fd_set w;FD_ZERO(&w);FD_SET(s,&w);timeval tv{0,350000};if(select(s+1,nullptr,&w,nullptr,&tv)>0){int e=0;socklen_t len=sizeof(e);getsockopt(s,SOL_SOCKET,SO_ERROR,&e,&len);open=e==0;}}close(s);
#endif
 }freeaddrinfo(res);return open;}
static const char b64[]="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";static std::string base64(const std::string&s){std::string o;for(size_t i=0;i<s.size();i+=3){unsigned a=(unsigned char)s[i],bb=i+1<s.size()?(unsigned char)s[i+1]:0,cc=i+2<s.size()?(unsigned char)s[i+2]:0;unsigned n=(a<<16)|(bb<<8)|cc;o+=b64[(n>>18)&63];o+=b64[(n>>12)&63];o+=i+1<s.size()?b64[(n>>6)&63]:'=';o+=i+2<s.size()?b64[n&63]:'=';}return o;}
int main(){
#ifdef _WIN32
 WSADATA w;WSAStartup(MAKEWORD(2,2),&w);
#endif
 if(!first_run()){std::cerr<<"Could not save first-run settings.\n";return 1;}while(true){std::cout<<"\n  K A P U T   /   C++\n  ─────────────────────────────\n  [1] DNS lookup\n  [2] TCP port check (authorized targets)\n  [3] Base64 encode\n  [4] Settings location\n  [q] Quit\n";auto c=ask("  Select: ");if(c=="q"||c=="Q")break;if(c=="1")resolve(ask("  Domain/IP: "));else if(c=="2"){auto saved=default_target();auto h=ask(saved.empty()?"  Host/IP: ":("  Host/IP ["+saved+"]: "));if(h.empty())h=saved;try{for(int p:ports(ask("  Ports: ")))std::cout<<"  "<<p<<"  "<<(tcp(h,p)?"open":"closed/filtered")<<"\n";}catch(const std::exception&e){std::cout<<"  "<<e.what()<<"\n";}}else if(c=="3")std::cout<<"  "<<base64(ask("  Text: "))<<"\n";else if(c=="4")std::cout<<"  "<<config()<<"\n";else std::cout<<"  Choose one of the listed options.\n";}
#ifdef _WIN32
 WSACleanup();
#endif
}
