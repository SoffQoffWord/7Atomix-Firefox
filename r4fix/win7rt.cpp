#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <delayimp.h>
#include <string.h>

// The seven WinRT imports shared by Gecko and the launcher. WRL requires
// HStringReference construction to succeed even if activation fails.
namespace {
struct Ref { DWORD flags, len, reserved[2]; const WCHAR* data; };
struct Owned { Ref ref; LONG count; WCHAR data[1]; };
static_assert(sizeof(Ref)==(sizeof(void*)==8?24:20));
HRESULT WINAPI refString(const WCHAR* text, UINT32 len, Ref* header, Ref** out) {
 if(!header || !out) return E_POINTER;
 *out=nullptr;
 if(!len) return S_OK;
 if(!text) return E_POINTER;
 if(text[len]) return E_INVALIDARG;
 *header={1,len,{0,0},text};
 *out=header;
 return S_OK;
}
HRESULT WINAPI copyString(const WCHAR* text,UINT32 len,Ref** out) {
 if(!out)return E_POINTER;
 *out=nullptr;
 if(!len)return S_OK;
 if(!text)return E_POINTER;
 if(len>(size_t(-1)-sizeof(Owned))/sizeof(WCHAR))return E_OUTOFMEMORY;
 auto p=static_cast<Owned*>(HeapAlloc(GetProcessHeap(),0,sizeof(Owned)+size_t(len)*2));
 if(!p)return E_OUTOFMEMORY;
 memcpy(p->data,text,size_t(len)*2);
 p->data[len]=0;
 p->ref={0,len,{0,0},p->data};
 p->count=1;
 *out=&p->ref;
 return S_OK;
}
HRESULT WINAPI dropString(Ref* s){
 if(s && !(s->flags&1) && !InterlockedDecrement(&reinterpret_cast<Owned*>(s)->count))
   HeapFree(GetProcessHeap(),0,s);
 return S_OK;
}
const WCHAR* WINAPI buffer(Ref* s,UINT32* len){
 if(len)*len=s?s->len:0;
 return s?s->data:L"";
}
HRESULT WINAPI compare(Ref* a,Ref* b,INT32* out){
 if(!out)return E_POINTER;
 UINT32 m,n;
 auto x=buffer(a,&m), y=buffer(b,&n);
 for(UINT32 i=0;i<m && i<n;i++){
   if(x[i]!=y[i]){*out=x[i]<y[i]?-1:1;return S_OK;}
 }
 *out=(m>n)-(m<n);return S_OK;
}
HRESULT WINAPI activate(Ref*,void** out){
 if(!out)return E_POINTER;
 *out=nullptr;return REGDB_E_CLASSNOTREG;
}
HRESULT WINAPI factory(Ref* s,const GUID*,void** out){return activate(s,out);}
FARPROC WINAPI win7Delay(unsigned event,PDelayLoadInfo info) {
 if(event!=dliStartProcessing || !info->dlp.fImportByName)return nullptr;
 const char* dll=info->szDll;
 bool strings=!_stricmp(dll,"api-ms-win-core-winrt-string-l1-1-0.dll");
 if(!strings && _stricmp(dll,"api-ms-win-core-winrt-l1-1-0.dll"))return nullptr;
#ifndef ATOMIX_TEST_WIN7
 const DWORD v=GetVersion();
 if(LOBYTE(v)!=6 || HIBYTE(v)!=1)return nullptr;
#endif
 const char* name=info->dlp.szProcName;
#define MATCH(n,f) if(!strcmp(name,#n))return reinterpret_cast<FARPROC>(f)
 if(strings){
   MATCH(WindowsCreateStringReference,refString);
   MATCH(WindowsCreateString,copyString);
   MATCH(WindowsDeleteString,dropString);
   MATCH(WindowsGetStringRawBuffer,buffer);
   MATCH(WindowsCompareStringOrdinal,compare);
 }else{
   MATCH(RoActivateInstance,activate);
   MATCH(RoGetActivationFactory,factory);
 }
 return nullptr;
}
}
extern "C" const PfnDliHook __pfnDliNotifyHook2=win7Delay;

