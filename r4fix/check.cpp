#include <windows.h>
#include <roapi.h>
#include <winstring.h>
#include <stdio.h>
int main(){
 HSTRING a{},b{};HSTRING_HEADER header{};
 if(FAILED(WindowsCreateStringReference(L"Windows.Test.Invalid",20,&header,&a)))return 1;
 if(FAILED(WindowsCreateString(L"Windows.Test.Invalid",20,&b)))return 2;
 INT32 cmp=9;UINT32 n=0;
 if(FAILED(WindowsCompareStringOrdinal(a,b,&cmp))||cmp)return 3;
 if(WindowsGetStringRawBuffer(b,&n)[0]!='W'||n!=20)return 4;
 IInspectable* o=(IInspectable*)1;
 if(RoActivateInstance(a,&o)!=REGDB_E_CLASSNOTREG||o)return 5;
 void* f=(void*)1;GUID g={};
 if(RoGetActivationFactory(b,g,&f)!=REGDB_E_CLASSNOTREG||f)return 6;
 if(FAILED(WindowsDeleteString(a))||FAILED(WindowsDeleteString(b)))return 7;
 puts("All 7 WinRT fallback calls passed");return 0;
}
